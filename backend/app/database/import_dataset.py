
import csv
from pathlib import Path

from app.database.connection import SessionLocal
from app.database.models import Ticket, Message, TicketEvent, Queue

CSV_PATH = Path("data/synthetic_tickets_600.csv")

QUEUE_MAPPING = {
    "security": "Security",
    "technical": "Technical",
    "billing": "Billing",
    "account": "Account",
    "general": "General",
}

def import_tickets():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

    db = SessionLocal()

    imported = 0
    skipped = 0

    try:
        with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                ticket_number = row['ticket_id']

                # Avoid importing the same ticket twice.
                existing = db.query(Ticket).filter(
                    Ticket.ticket_number == ticket_number
                ).first()

                if existing:
                    skipped += 1
                    continue

                queue_name = QUEUE_MAPPING[row["expected_queue"].lower()]

                queue = db.query(Queue).filter(
                    Queue.name == queue_name
                ).first()

                if not queue:
                    raise ValueError(f"Queue not found: {queue_name}")

                ticket = Ticket(
                    ticket_number=ticket_number,
                    customer_name=row["customer_name"],
                    customer_email=row["customer_email"],
                    language=row["language"],
                    script=row["script"],
                    category=row["category"],
                    urgency=row["urgency"],
                    queue_id=queue.id,
                    status="open",
                    is_synthetic=True
                )

                db.add(ticket)
                db.flush()

                db.add(Message(
                    ticket_id=ticket.id,
                    sender_type="customer",
                    content=row["message"],
                    is_internal=False,
                ))

                db.add(TicketEvent(
                    ticket_id=ticket.id,
                    event_type="CREATED",
                    details="Synthetic evaluation ticket imported.",
                ))

                imported += 1

        db.commit()

        print(f"Imported: {imported}")
        print(f"Skipped (already existed): {skipped}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

if __name__ == "__main__":
    import_tickets()