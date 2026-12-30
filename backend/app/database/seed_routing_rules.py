from app.database.connection import SessionLocal
from app.database.models import Queue, RoutingRule


def seed_routing_rules():
    db = SessionLocal()

    try:
        # Create queues if they don't exist
        queue_names = [
            "Security",
            "Billing",
            "Account",
            "Technical",
            "General",
            "Triage"
        ]

        queues = {}

        for name in queue_names:
            queue = db.query(Queue).filter(
                Queue.name == name
            ).first()

            if not queue:
                queue = Queue(
                    name=name,
                    description=f"{name.capitalize()} support queue"
                )
                db.add(queue)
                db.flush()

            queues[name] = queue.id

        # Default routing rules
        rules = [
            {
                "name": "Security incidents",
                "rule_order": 1,
                "condition_type": "category",
                "conditions": {"category": "security"},
                "queue_id": queues["Security"],
                "set_urgency": "high"
            },
            {
                "name": "Low confidence tickets",
                "rule_order": 2,
                "condition_type": "confidence",
                "conditions": {"max": 0.70},
                "queue_id": queues["Triage"],
                "set_urgency": None
            },
            {
                "name": "Billing tickets",
                "rule_order": 3,
                "condition_type": "category",
                "conditions": {"category": "billing"},
                "queue_id": queues["Billing"],
                "set_urgency": None
            },
            {
                "name": "Account tickets",
                "rule_order": 4,
                "condition_type": "category",
                "conditions": {"category": "account"},
                "queue_id": queues["Account"],
                "set_urgency": None
            },
            {
                "name": "Technical tickets",
                "rule_order": 5,
                "condition_type": "category",
                "conditions": {"category": "technical"},
                "queue_id": queues["Technical"],
                "set_urgency": None
            },
            {
                "name": "Other tickets",
                "rule_order": 6,
                "condition_type": "category",
                "conditions": {"category": "other"},
                "queue_id": queues["General"],
                "set_urgency": None
            }
        ]

        for rule_data in rules:
            existing = db.query(RoutingRule).filter(
                RoutingRule.rule_order == rule_data["rule_order"]
            ).first()

            if not existing:
                db.add(RoutingRule(**rule_data))

        db.commit()
        print("Default queues and routing rules created successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_routing_rules()