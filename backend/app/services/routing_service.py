
import logging

from sqlalchemy.orm import Session

from app.database.models import Queue, RoutingRule

logger = logging.getLogger(__name__)

def matches_rule(rule, classification):
    conditions = rule.conditions or {}

    # Existing category rules
    if rule.condition_type == "category":
        return (
            classification.get("category")
            == conditions.get("category")
        )

    # Existing confidence rules
    if rule.condition_type == "confidence":
        confidence = classification.get("confidence")

        if confidence is None:
            return False

        minimum = conditions.get("min")
        maximum = conditions.get("max")

        if minimum is not None and confidence < minimum:
            return False

        if maximum is not None and confidence > maximum:
            return False

        return True

    # New combined conditions: ALL conditions must match
    if rule.condition_type == "all":
        supported_fields = {
            "category",
            "urgency",
            "language",
            "script"
        }

        # Reject empty or unsupported conditions
        if not conditions:
            return False

        for field, expected_value in conditions.items():

            if field in supported_fields:
                if classification.get(field) != expected_value:
                    return False

            elif field == "confidence_min":
                confidence = classification.get("confidence")

                if confidence is None or confidence < expected_value:
                    return False

            elif field == "confidence_max":
                confidence = classification.get("confidence")

                if confidence is None or confidence > expected_value:
                    return False

            else:
                return False

        return True

    return False


def route_ticket(db: Session, classification: dict):
    logger.info(
        "Automatic routing started: category=%s urgency=%s language=%s confidence=%s",
        classification.get("category"),
        classification.get("urgency"),
        classification.get("language"),
        classification.get("confidence"),
    )

    rules = (
        db.query(RoutingRule)
        .filter(RoutingRule.is_active.is_(True))
        .order_by(RoutingRule.rule_order)
        .all()
    )

    for rule in rules:
        if matches_rule(rule, classification):

            queue = db.query(Queue).filter(
                Queue.id == rule.queue_id
            ).first()

            if not queue:
                logger.error(
                    "Routing failed: queue_id=%s not found for rule_id=%s (%s)",
                    rule.queue_id,
                    rule.id,
                    rule.name,
                )
                raise ValueError(
                    f"Queue not found for rule: {rule.name}"
                )

            urgency = (
                rule.set_urgency
                if rule.set_urgency is not None
                else classification.get("urgency")
            )

            logger.info(
                "Routing rule matched: rule_id=%s rule_name=%s assigned_queue=%s urgency=%s",
                rule.id,
                rule.name,
                queue.name,
                urgency,
            )

            if queue.name == "Triage":
                logger.info(
                    "Ticket sent to Triage queue (confidence=%s)",
                    classification.get("confidence"),
                )

            return {
                "queue": queue,
                "rule": rule,
                "urgency": urgency
            }

    general_queue = db.query(Queue).filter(
        Queue.name == "General"
    ).first()

    if not general_queue:
        logger.error("Routing failed: fallback General queue does not exist")
        raise ValueError("General queue does not exist")

    logger.info(
        "No routing rule matched; assigned to fallback queue=%s urgency=%s",
        general_queue.name,
        classification.get("urgency"),
    )

    return {
        "queue": general_queue,
        "rule": None,
        "urgency": classification.get("urgency")
    }