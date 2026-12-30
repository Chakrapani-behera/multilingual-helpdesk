import pytest

from app.database.models import Queue, Ticket, Message
from app.services.auth_service import create_access_token


@pytest.fixture
def triage_queue(db_session):
    queue = Queue(
        name="Triage",
        description="Tickets awaiting classification"
    )
    db_session.add(queue)
    db_session.flush()
    return queue


@pytest.fixture
def ticket_record(db_session, triage_queue):
    ticket = Ticket(
        ticket_number="TKT-RATE001",
        customer_name="Test Customer",
        customer_email="customer@test.com",
        status="open",
        queue_id=triage_queue.id,
        language="english",
        classification_status="completed"
    )

    db_session.add(ticket)
    db_session.flush()

    message = Message(
        ticket_id=ticket.id,
        sender_type="customer",
        content="I need help with my account.",
        is_internal=False
    )

    db_session.add(message)
    db_session.commit()
    db_session.refresh(ticket)

    return ticket


def test_public_ticket_tracking_rate_limit(client, ticket_record):
    url = f"/api/public/tickets/{ticket_record.ticket_number}"
    params = {"email": "customer@test.com"}

    for _ in range(20):
        response = client.get(url, params=params)
        assert response.status_code == 200

    response = client.get(url, params=params)

    assert response.status_code == 429


def test_public_customer_message_rate_limit(client, ticket_record):
    url = (
        f"/api/public/tickets/"
        f"{ticket_record.ticket_number}/messages"
    )

    params = {"email": "customer@test.com"}
    payload = {"content": "I need another update on my ticket."}

    for _ in range(10):
        response = client.post(
            url,
            params=params,
            json=payload
        )
        assert response.status_code == 200

    response = client.post(
        url,
        params=params,
        json=payload
    )

    assert response.status_code == 429


def test_ticket_creation_rate_limit(
    client,
    triage_queue,
    monkeypatch
):
    async def fake_classify_ticket(message, db):
        raise ValueError("Mock classification failure")

    monkeypatch.setattr(
        "app.routers.tickets.classify_ticket",
        fake_classify_ticket
    )

    url = "/api/tickets/"

    payload = {
        "customer_name": "Test Customer",
        "customer_email": "customer@test.com",
        "message": "I cannot access my account."
    }

    for _ in range(5):
        response = client.post(url, json=payload)
        assert response.status_code == 201

    response = client.post(url, json=payload)

    assert response.status_code == 429


def test_email_import_rate_limit(client, monkeypatch):
    async def fake_create_ticket(request, data, db):
        return {"message": "Mock ticket imported"}

    monkeypatch.setattr(
        "app.routers.tickets.create_ticket",
        fake_create_ticket
    )

    url = "/api/tickets/import-email"

    payload = {
        "customer_name": "Test Customer",
        "customer_email": "customer@test.com",
        "subject": "Account problem",
        "body": "I cannot access my account."
    }

    for _ in range(5):
        response = client.post(url, json=payload)
        assert response.status_code == 200

    response = client.post(url, json=payload)

    assert response.status_code == 429


def test_ai_reply_draft_rate_limit(
    client,
    test_agent,
    ticket_record,
    monkeypatch
):
    async def fake_generate_reply(language, conversation, db):
        return "Thank you for contacting our support team."

    monkeypatch.setattr(
        "app.routers.messages.generate_reply",
        fake_generate_reply
    )

    token = create_access_token(test_agent.id)
    client.cookies.set("access_token", token)

    url = f"/api/tickets/{ticket_record.id}/draft-reply"

    for _ in range(10):
        response = client.post(url)
        assert response.status_code == 200

    response = client.post(url)

    assert response.status_code == 429


def test_login_rate_limit(client):
    url = "/api/auth/login"

    invalid_credentials = {
        "username": "unknown@test.com",
        "password": "WrongPassword123"
    }

    for _ in range(5):
        response = client.post(
            url,
            data=invalid_credentials
        )
        assert response.status_code == 401

    response = client.post(
        url,
        data=invalid_credentials
    )

    assert response.status_code == 429


def test_refresh_token_rate_limit(client):
    url = "/api/auth/refresh"

    for _ in range(5):
        response = client.post(url)
        assert response.status_code == 401

    response = client.post(url)

    assert response.status_code == 429