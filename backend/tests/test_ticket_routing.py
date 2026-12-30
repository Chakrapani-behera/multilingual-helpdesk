import pytest

from app.database.models import Queue, RoutingRule
from app.services.routing_service import matches_rule, route_ticket


@pytest.fixture
def queues(db_session):
    names = ["Security", "Billing", "Technical", "Account", "General", "Triage"]

    result = {}

    for name in names:
        queue = Queue(name=name)
        db_session.add(queue)
        db_session.flush()
        result[name.lower()] = queue

    return result


def create_rule(
    db_session,
    queue,
    name,
    order,
    condition_type,
    conditions,
    set_urgency=None,
    is_active=True
):
    rule = RoutingRule(
        name=name,
        rule_order=order,
        condition_type=condition_type,
        conditions=conditions,
        queue_id=queue.id,
        set_urgency=set_urgency,
        is_active=is_active
    )

    db_session.add(rule)
    db_session.flush()

    return rule


@pytest.fixture
def classification():
    return {
        "language": "english",
        "script": "latin",
        "category": "technical",
        "urgency": "medium",
        "confidence": 0.95
    }


def test_category_rule_matches(classification, queues, db_session):
    rule = create_rule(
        db_session,
        queues["technical"],
        "Technical tickets",
        1,
        "category",
        {"category": "technical"}
    )

    assert matches_rule(rule, classification) is True


def test_category_rule_does_not_match(classification, queues, db_session):
    rule = create_rule(
        db_session,
        queues["billing"],
        "Billing tickets",
        1,
        "category",
        {"category": "billing"}
    )

    assert matches_rule(rule, classification) is False


def test_confidence_rule_matches(classification, queues, db_session):
    rule = create_rule(
        db_session,
        queues["technical"],
        "High confidence",
        1,
        "confidence",
        {"min": 0.90, "max": 1.0}
    )

    assert matches_rule(rule, classification) is True


def test_confidence_rule_without_confidence_does_not_match(
    queues, db_session
):
    rule = create_rule(
        db_session,
        queues["technical"],
        "Confidence check",
        1,
        "confidence",
        {"min": 0.70}
    )

    assert matches_rule(rule, {"category": "technical"}) is False


def test_all_conditions_match(classification, queues, db_session):
    rule = create_rule(
        db_session,
        queues["technical"],
        "English technical",
        1,
        "all",
        {
            "category": "technical",
            "language": "english",
            "script": "latin",
            "urgency": "medium",
            "confidence_min": 0.90
        }
    )

    assert matches_rule(rule, classification) is True


def test_all_conditions_fail_if_one_does_not_match(
    classification, queues, db_session
):
    rule = create_rule(
        db_session,
        queues["technical"],
        "Hindi technical",
        1,
        "all",
        {
            "category": "technical",
            "language": "hindi"
        }
    )

    assert matches_rule(rule, classification) is False


def test_empty_all_conditions_do_not_match(
    classification, queues, db_session
):
    rule = create_rule(
        db_session,
        queues["technical"],
        "Empty rule",
        1,
        "all",
        {}
    )

    assert matches_rule(rule, classification) is False


def test_unsupported_condition_does_not_match(
    classification, queues, db_session
):
    rule = create_rule(
        db_session,
        queues["technical"],
        "Unsupported rule",
        1,
        "all",
        {"unknown_field": "value"}
    )

    assert matches_rule(rule, classification) is False


def test_route_ticket_uses_matching_rule(
    classification, queues, db_session
):
    create_rule(
        db_session,
        queues["technical"],
        "Technical tickets",
        1,
        "category",
        {"category": "technical"}
    )

    result = route_ticket(db_session, classification)

    assert result["queue"].name == "Technical"
    assert result["rule"].name == "Technical tickets"
    assert result["urgency"] == "medium"


def test_route_ticket_uses_rule_urgency_override(
    classification, queues, db_session
):
    create_rule(
        db_session,
        queues["technical"],
        "Urgent technical tickets",
        1,
        "category",
        {"category": "technical"},
        set_urgency="high"
    )

    result = route_ticket(db_session, classification)

    assert result["queue"].name == "Technical"
    assert result["urgency"] == "high"


def test_route_ticket_uses_first_matching_rule(
    classification, queues, db_session
):
    create_rule(
        db_session,
        queues["billing"],
        "First rule",
        1,
        "category",
        {"category": "technical"}
    )

    create_rule(
        db_session,
        queues["technical"],
        "Second rule",
        2,
        "category",
        {"category": "technical"}
    )

    result = route_ticket(db_session, classification)

    assert result["queue"].name == "Billing"
    assert result["rule"].name == "First rule"


def test_inactive_rule_is_ignored(
    classification, queues, db_session
):
    create_rule(
        db_session,
        queues["billing"],
        "Inactive rule",
        1,
        "category",
        {"category": "technical"},
        is_active=False
    )

    result = route_ticket(db_session, classification)

    assert result["queue"].name == "General"
    assert result["rule"] is None


def test_no_matching_rule_uses_general_queue(
    classification, queues, db_session
):
    result = route_ticket(db_session, classification)

    assert result["queue"].name == "General"
    assert result["rule"] is None
    assert result["urgency"] == "medium"


def test_missing_general_queue_raises_error(
    classification, db_session
):
    with pytest.raises(ValueError, match="General queue does not exist"):
        route_ticket(db_session, classification)