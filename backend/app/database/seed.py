
from app.database.connection import SessionLocal
from app.database.models import Queue

DEFAULT_QUEUES = [
    {
        "name": "Security",
        "description": "Handles hacked accounts, ransomware, and security threats."
    },
    {
        "name": "Technical",
        "description": "Handles software bugs and technical problems."
    },
    {
        "name": "Billing",
        "description": "Handles payments, invoices, and refunds."
    },
    {
        "name": "Account",
        "description": "Handles login, registration, and account access."
    },
    {
        "name": "General",
        "description": "Handles general customer queries."
    },
    {
        "name": "Triage",
        "description": "Handles tickets that need manual review."
    }
]


def seed_queues():
    db = SessionLocal()

    try:
        for queue_data in DEFAULT_QUEUES:

            existing_queue = (
                db.query(Queue)
                .filter(Queue.name == queue_data["name"])
                .first()
            )

            if existing_queue:
                continue

            queue = Queue(**queue_data)
            db.add(queue)

        db.commit()
        print("Default queues created successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_queues()
