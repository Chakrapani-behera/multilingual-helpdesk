from app.database.connection import SessionLocal
from app.services.routing_service import route_ticket


test_cases = [
    {
        "category": "other",
        "urgency": "low",
        "confidence": 0.45
    },
    {
        "category": "security",
        "urgency": "high",
        "confidence": 0.95
    },
    {
        "category": "technical",
        "urgency": "high",
        "confidence": 0.85
    },
    {
        "category": "technical",
        "urgency": "low",
        "confidence": 0.85
    }
]

db = SessionLocal()

try:
    for classification in test_cases:
        result = route_ticket(db, classification)

        print(
            classification["category"],
            classification["confidence"],
            "->",
            result["queue"].name,
            "| Rule:",
            result["rule"].name if result["rule"] else "Fallback"
        )

finally:
    db.close()