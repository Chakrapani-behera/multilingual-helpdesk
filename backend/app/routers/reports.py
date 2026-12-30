from datetime import timezone
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.database.connection import get_db
from app.database.models import Ticket, User,ClassificationFeedback
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)


@router.get("/ticket-volume")
def get_ticket_volume(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Only agents and admins can access reports
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to view reports"
        )

    logger.info("Report generation started: report=ticket-volume user_id=%s", current_user.id)

    try:
        # Count tickets grouped by language
        language_rows = (
            db.query(
                Ticket.language,
                func.count(Ticket.id).label("ticket_count")
            )
            .group_by(Ticket.language)
            .all()
        )

        # Count tickets grouped by category
        category_rows = (
            db.query(
                Ticket.category,
                func.count(Ticket.id).label("ticket_count")
            )
            .group_by(Ticket.category)
            .all()
        )

        return {
            "by_language": [
                {
                    "language": language,
                    "ticket_count": count
                }
                for language, count in language_rows
            ],
            "by_category": [
                {
                    "category": category,
                    "ticket_count": count
                }
                for category, count in category_rows
            ]
        }
    except Exception:
        logger.exception("Report generation failed: report=ticket-volume user_id=%s", current_user.id)
        raise HTTPException(status_code=500, detail="Could not generate report")

@router.get("/routing-accuracy")
def get_routing_accuracy(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to view reports"
        )

    logger.info("Report generation started: report=routing-accuracy user_id=%s", current_user.id)

    try:
        # Determine the final queue approved by the agent.
        approved_queue = case(
            (
                ClassificationFeedback.review_status == "confirmed",
                ClassificationFeedback.predicted_queue_id
            ),
            (
                ClassificationFeedback.review_status == "corrected",
                ClassificationFeedback.corrected_queue_id
            ),
            else_=None
        ).label("approved_queue_id")

        reviewed_tickets = (
            db.query(
                ClassificationFeedback.predicted_queue_id,
                approved_queue
            )
            .filter(
                ClassificationFeedback.review_status.in_(
                    ["confirmed", "corrected"]
                ),
                ClassificationFeedback.predicted_queue_id.isnot(None)
            )
            .subquery()
        )

        # Exclude records without an approved queue.
        valid_reviews = db.query(reviewed_tickets).filter(
            reviewed_tickets.c.approved_queue_id.isnot(None)
        ).subquery()

        total_evaluated = db.query(
            func.count()
        ).select_from(valid_reviews).scalar() or 0

        correct_predictions = db.query(
            func.sum(
                case(
                    (
                        valid_reviews.c.predicted_queue_id
                        == valid_reviews.c.approved_queue_id,
                        1
                    ),
                    else_=0
                )
            )
        ).scalar() or 0

        accuracy = (
            round(correct_predictions / total_evaluated * 100, 2)
            if total_evaluated > 0
            else None
        )

        return {
            "total_evaluated": total_evaluated,
            "correct_predictions": correct_predictions,
            "incorrect_predictions": (
                total_evaluated - correct_predictions
            ),
            "routing_accuracy_percentage": accuracy
        }
    except Exception:
        logger.exception("Report generation failed: report=routing-accuracy user_id=%s", current_user.id)
        raise HTTPException(status_code=500, detail="Could not generate report")

@router.get("/response-times")
def get_response_times(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to view reports"
        )

    logger.info("Report generation started: report=response-times user_id=%s", current_user.id)

    try:
        tickets = db.query(Ticket).all()

        first_response_times = []
        resolution_times = []

        for ticket in tickets:

            # Calculate first response time
            if ticket.first_response_at is not None:
                created_at = ticket.created_at
                first_response_at = ticket.first_response_at

                if created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=timezone.utc)

                if first_response_at.tzinfo is None:
                    first_response_at = first_response_at.replace(
                        tzinfo=timezone.utc
                    )

                duration = (
                    first_response_at - created_at
                ).total_seconds()

                first_response_times.append(duration)

            # Calculate resolution time
            if ticket.resolved_at is not None:
                created_at = ticket.created_at
                resolved_at = ticket.resolved_at

                if created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=timezone.utc)

                if resolved_at.tzinfo is None:
                    resolved_at = resolved_at.replace(
                        tzinfo=timezone.utc
                    )

                duration = (
                    resolved_at - created_at
                ).total_seconds()

                resolution_times.append(duration)

        average_first_response = (
            round(sum(first_response_times) / len(first_response_times), 2)
            if first_response_times else None
        )

        average_resolution = (
            round(sum(resolution_times) / len(resolution_times), 2)
            if resolution_times else None
        )

        return {
            "tickets_with_first_response": len(first_response_times),
            "tickets_resolved": len(resolution_times),
            "average_first_response_seconds": average_first_response,
            "average_resolution_seconds": average_resolution
        }
    except Exception:
        logger.exception("Report generation failed: report=response-times user_id=%s", current_user.id)
        raise HTTPException(status_code=500, detail="Could not generate report")
    

@router.get("/language-accuracy")
def get_language_accuracy(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["agent", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to view reports"
        )

    logger.info("Report generation started: report=language-accuracy user_id=%s", current_user.id)

    try:
        languages = ["english", "hindi", "bangla"]

        results = {
            language: {
                "language": language,
                "total_evaluated": 0,
                "correct_predictions": 0,
                "incorrect_predictions": 0,
                "accuracy_percentage": None,
            }
            for language in languages
        }

        feedback_records = (
            db.query(
                ClassificationFeedback.predicted_language,
                ClassificationFeedback.corrected_language,
                ClassificationFeedback.review_status
            )
            .filter(
                ClassificationFeedback.review_status.in_(
                    ["confirmed", "corrected"]
                ),
                ClassificationFeedback.predicted_language.isnot(None)
            )
            .all()
        )

        for record in feedback_records:

            predicted_language = record.predicted_language

            # For confirmed records, the predicted language is correct.
            if record.review_status == "confirmed":
                actual_language = predicted_language

            # For corrected records, use the agent's corrected language.
            else:
                actual_language = record.corrected_language

            # Skip records without a valid ground-truth language.
            if actual_language not in results:
                continue

            language_result = results[actual_language]

            language_result["total_evaluated"] += 1

            if predicted_language == actual_language:
                language_result["correct_predictions"] += 1
            else:
                language_result["incorrect_predictions"] += 1

        # Calculate accuracy for each language.
        for result in results.values():

            total = result["total_evaluated"]

            if total > 0:
                result["accuracy_percentage"] = round(
                    result["correct_predictions"] / total * 100,
                    2
                )

        return {
            "by_language": list(results.values())
        }
    except Exception:
        logger.exception("Report generation failed: report=language-accuracy user_id=%s", current_user.id)
        raise HTTPException(status_code=500, detail="Could not generate report")



