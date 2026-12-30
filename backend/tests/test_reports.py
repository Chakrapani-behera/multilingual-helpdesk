from datetime import datetime, timedelta, timezone

from app.main import app
from app.services.auth_service import get_current_user
from app.database.models import (
    User,
    Queue,
    Ticket,
    ClassificationFeedback,
)


def authenticate_as(user):
    app.dependency_overrides[get_current_user] = lambda: user


def create_ticket(
    db_session,
    ticket_number,
    language="english",
    category="technical",
    created_at=None,
    first_response_at=None,
    resolved_at=None,
):
    ticket = Ticket(
        ticket_number=ticket_number,
        customer_name="Test Customer",
        customer_email=f"{ticket_number}@test.com",
        language=language,
        category=category,
        created_at=created_at or datetime.now(timezone.utc),
        first_response_at=first_response_at,
        resolved_at=resolved_at,
    )

    db_session.add(ticket)
    db_session.flush()

    return ticket


# --------------------------------
# Ticket volume tests
# --------------------------------

def test_ticket_volume_counts_languages_and_categories(
    client, db_session, test_agent
):
    authenticate_as(test_agent)

    create_ticket(db_session, "T-001", "english", "technical")
    create_ticket(db_session, "T-002", "hindi", "billing")
    create_ticket(db_session, "T-003", "english", "technical")

    response = client.get("/api/reports/ticket-volume")

    assert response.status_code == 200

    data = response.json()

    languages = {
        item["language"]: item["ticket_count"]
        for item in data["by_language"]
    }

    categories = {
        item["category"]: item["ticket_count"]
        for item in data["by_category"]
    }

    assert languages == {"english": 2, "hindi": 1}
    assert categories == {"technical": 2, "billing": 1}


def test_ticket_volume_empty_database(
    client, test_admin
):
    authenticate_as(test_admin)

    response = client.get("/api/reports/ticket-volume")

    assert response.status_code == 200
    assert response.json() == {
        "by_language": [],
        "by_category": [],
    }


# --------------------------------
# Routing accuracy tests
# --------------------------------

def test_routing_accuracy_calculation(
    client, db_session, test_agent
):
    authenticate_as(test_agent)

    security_queue = Queue(name="Security")
    billing_queue = Queue(name="Billing")

    db_session.add_all([security_queue, billing_queue])
    db_session.flush()

    ticket1 = create_ticket(db_session, "T-101")
    ticket2 = create_ticket(db_session, "T-102")

    # First prediction was correct.
    feedback1 = ClassificationFeedback(
        ticket_id=ticket1.id,
        predicted_queue_id=security_queue.id,
        corrected_by=test_agent.id,
        review_status="confirmed",
    )

    # Second prediction was corrected by the agent.
    feedback2 = ClassificationFeedback(
        ticket_id=ticket2.id,
        predicted_queue_id=security_queue.id,
        corrected_queue_id=billing_queue.id,
        corrected_by=test_agent.id,
        review_status="corrected",
    )

    db_session.add_all([feedback1, feedback2])
    db_session.flush()

    response = client.get("/api/reports/routing-accuracy")

    assert response.status_code == 200

    data = response.json()

    assert data["total_evaluated"] == 2
    assert data["correct_predictions"] == 1
    assert data["incorrect_predictions"] == 1
    assert data["routing_accuracy_percentage"] == 50.0


def test_routing_accuracy_without_feedback(
    client, test_admin
):
    authenticate_as(test_admin)

    response = client.get("/api/reports/routing-accuracy")

    assert response.status_code == 200

    data = response.json()

    assert data["total_evaluated"] == 0
    assert data["correct_predictions"] == 0
    assert data["incorrect_predictions"] == 0
    assert data["routing_accuracy_percentage"] is None


# --------------------------------
# Response time tests
# --------------------------------

def test_response_time_calculation(
    client, db_session, test_agent
):
    authenticate_as(test_agent)

    created_at = datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc)

    create_ticket(
        db_session,
        "T-201",
        created_at=created_at,
        first_response_at=created_at + timedelta(hours=2),
        resolved_at=created_at + timedelta(hours=5),
    )

    create_ticket(
        db_session,
        "T-202",
        created_at=created_at,
        first_response_at=created_at + timedelta(hours=4),
        resolved_at=created_at + timedelta(hours=7),
    )

    response = client.get("/api/reports/response-times")

    assert response.status_code == 200

    data = response.json()

    assert data["tickets_with_first_response"] == 2
    assert data["tickets_resolved"] == 2

    # Average of 2 and 4 hours = 3 hours.
    assert data["average_first_response_seconds"] == 10800.0

    # Average of 5 and 7 hours = 6 hours.
    assert data["average_resolution_seconds"] == 21600.0


def test_response_times_without_completed_tickets(
    client, db_session, test_agent
):
    authenticate_as(test_agent)

    create_ticket(
        db_session,
        "T-203",
        first_response_at=None,
        resolved_at=None,
    )

    response = client.get("/api/reports/response-times")

    assert response.status_code == 200

    data = response.json()

    assert data["tickets_with_first_response"] == 0
    assert data["tickets_resolved"] == 0
    assert data["average_first_response_seconds"] is None
    assert data["average_resolution_seconds"] is None


# --------------------------------
# Authorization tests
# --------------------------------

def test_reports_reject_unauthenticated_user(client):
    response = client.get("/api/reports/ticket-volume")

    assert response.status_code == 401


def test_reports_reject_customer_role(
    client, db_session
):
    customer = User(
        name="Test Customer",
        email="customer@test.com",
        password_hash="dummy-password",
        role="customer",
        is_active=True,
    )

    db_session.add(customer)
    db_session.flush()

    authenticate_as(customer)

    response = client.get("/api/reports/ticket-volume")

    assert response.status_code == 403