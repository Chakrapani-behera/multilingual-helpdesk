import asyncio
import json
from types import SimpleNamespace

import pytest

from app.services import classification_service


class FakeGroqClient:

    def __init__(self, content):
        self.content = content
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(
                create=self.create
            )
        )
        self.called = False

    async def create(self, **kwargs):
        self.called = True

        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=self.content
                    )
                )
            ]
        )


def valid_classification():
    return json.dumps({
        "language": "english",
        "script": "latin",
        "category": "technical",
        "urgency": "medium",
        "confidence": 0.95
    })


def test_empty_message_is_rejected(db_session):
    with pytest.raises(ValueError, match="cannot be empty"):
        asyncio.run(
            classification_service.classify_ticket(
                "   ",
                db_session
            )
        )


def test_classification_success(monkeypatch, db_session):
    fake_client = FakeGroqClient(valid_classification())

    monkeypatch.setattr(
        classification_service,
        "get_model_client",
        lambda db: (fake_client, "test-model")
    )

    result = asyncio.run(
        classification_service.classify_ticket(
            "My application is crashing.",
            db_session
        )
    )

    assert fake_client.called is True
    assert result["language"] == "english"
    assert result["category"] == "technical"
    assert result["urgency"] == "medium"
    assert result["confidence"] == 0.95


def test_invalid_model_response(monkeypatch, db_session):
    fake_client = FakeGroqClient("invalid json")

    monkeypatch.setattr(
        classification_service,
        "get_model_client",
        lambda db: (fake_client, "test-model")
    )

    with pytest.raises(ValueError, match="Invalid JSON"):
        asyncio.run(
            classification_service.classify_ticket(
                "My application is crashing.",
                db_session
            )
        )


def test_empty_model_response(monkeypatch, db_session):
    fake_client = FakeGroqClient("")

    monkeypatch.setattr(
        classification_service,
        "get_model_client",
        lambda db: (fake_client, "test-model")
    )

    with pytest.raises(ValueError, match="empty response"):
        asyncio.run(
            classification_service.classify_ticket(
                "My application is crashing.",
                db_session
            )
        )