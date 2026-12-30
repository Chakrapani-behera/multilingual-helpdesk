import asyncio
import logging

from openai import RateLimitError

from app.database.connection import get_db
from app.database.models import Ticket, Message
from app.services.classification_service import classify_ticket

logger = logging.getLogger(__name__)

# Evaluation settings
MAX_TICKETS_PER_RUN = 50
BATCH_SIZE = 10
REQUEST_DELAY_SECONDS = 7


async def evaluate_classifier():

    db_generator = get_db()
    db = next(db_generator)

    successful = 0
    failed = 0
    rate_limited = False

    try:
        # Fetch pending and failed synthetic tickets
        tickets = (
            db.query(Ticket)
            .filter(
                Ticket.is_synthetic.is_(True),
                Ticket.classification_status.in_(["pending", "failed"])
            )
            .order_by(Ticket.id.asc())
            .limit(MAX_TICKETS_PER_RUN)
            .all()
        )

        total = len(tickets)

        if total == 0:
            print("No pending or failed synthetic tickets found.")
            return

        print(f"\nFound {total} synthetic tickets.")
        print(f"Processing in batches of {BATCH_SIZE}.\n")

        for index, ticket in enumerate(tickets):

            # Save ID because rollback can expire ORM objects.
            ticket_id = ticket.id
            ticket_number = ticket.ticket_number

            try:
                # Get original customer message
                message = (
                    db.query(Message)
                    .filter(
                        Message.ticket_id == ticket_id,
                        Message.sender_type == "customer"
                    )
                    .order_by(Message.id.asc())
                    .first()
                )

                if not message or not message.content.strip():
                    raise ValueError("Customer message is empty.")

                # Mark as processing
                ticket.classification_status = "processing"
                ticket.classification_attempts += 1
                db.commit()

                # Call AI provider classification service
                result = await classify_ticket(message.content, db)

                # Validate result
                required_fields = [
                    "language",
                    "script",
                    "category",
                    "urgency",
                    "confidence"
                ]

                if not isinstance(result, dict) or any(
                    result.get(field) is None
                    for field in required_fields
                ):
                    raise ValueError(
                        "Classification returned incomplete results."
                    )

                # Save predictions only.
                # Preserve original synthetic labels.
                ticket.predicted_language = result["language"]
                ticket.predicted_script = result["script"]
                ticket.predicted_category = result["category"]
                ticket.predicted_urgency = result["urgency"]
                ticket.predicted_confidence = result["confidence"]

                ticket.classification_status = "completed"
                ticket.classification_error = None

                db.commit()

                successful += 1

                print(
                    f"[{index + 1}/{total}] "
                    f"{ticket_number} SUCCESS | "
                    f"Category: {result['category']} | "
                    f"Urgency: {result['urgency']}"
                )

            # Handle AI provider rate limit separately
            except RateLimitError as exc:

                db.rollback()

                # Reload ticket after rollback
                ticket = db.query(Ticket).filter(
                    Ticket.id == ticket_id
                ).first()

                if ticket is not None:
                    # Keep it pending so it can be retried later.
                    ticket.classification_status = "pending"
                    ticket.classification_error = str(exc)

                    # Rate-limited requests are not completed
                    # classification attempts.
                    ticket.classification_attempts = max(
                        0,
                        ticket.classification_attempts - 1
                    )

                    db.commit()

                rate_limited = True

                logger.warning(
                    "AI provider rate limit reached while processing %s",
                    ticket_number
                )

                print(
                    f"[{index + 1}/{total}] "
                    f"{ticket_number} SKIPPED: "
                    "AI provider rate limit reached."
                )

                print(
                    "\nStopping evaluation. "
                    "Remaining tickets will be processed later."
                )

                # Stop sending further API requests.
                break

            except Exception as exc:

                db.rollback()

                # Reload ticket after rollback
                ticket = db.query(Ticket).filter(
                    Ticket.id == ticket_id
                ).first()

                if ticket is not None:
                    ticket.classification_status = "failed"
                    ticket.classification_error = str(exc)
                    db.commit()

                failed += 1

                print(
                    f"[{index + 1}/{total}] "
                    f"{ticket_number} FAILED: {exc}"
                )

                logger.exception(
                    "Evaluation failed for ticket %s",
                    ticket_number
                )

            # Print batch progress
            if (index + 1) % BATCH_SIZE == 0:
                print(
                    f"\n--- Batch completed: "
                    f"{(index + 1) // BATCH_SIZE} ---"
                )

                print(
                    f"Successful: {successful} | "
                    f"Failed: {failed}\n"
                )

            # Wait before next API request
            if index < total - 1 and not rate_limited:
                await asyncio.sleep(REQUEST_DELAY_SECONDS)

        # Calculate actual pending tickets from database
        remaining_pending = (
            db.query(Ticket)
            .filter(
                Ticket.is_synthetic.is_(True),
                Ticket.classification_status == "pending"
            )
            .count()
        )

        remaining_failed = (
            db.query(Ticket)
            .filter(
                Ticket.is_synthetic.is_(True),
                Ticket.classification_status == "failed"
            )
            .count()
        )

        print("\n========== EVALUATION SUMMARY ==========")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Rate limited: {'Yes' if rate_limited else 'No'}")
        print(f"Remaining pending: {remaining_pending}")
        print(f"Remaining failed: {remaining_failed}")
        print("========================================")

    finally:
        db_generator.close()


if __name__ == "__main__":
    asyncio.run(evaluate_classifier())