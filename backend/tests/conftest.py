import os

# Ensure required environment variables exist before importing the app.
os.environ.setdefault("GROQ_API_KEY", "test-api-key")
os.environ.setdefault("GROQ_MODEL", "test-model")
os.environ["SETTINGS_ENCRYPTION_KEY"] = (
    "MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA="
)
os.environ["JWT_SECRET_KEY"] = (
    "test-jwt-secret-key-for-testing-at-least-32-bytes"
)

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from fastapi.testclient import TestClient
from app.rate_limiter import limiter
# Create a separate in-memory SQLite database.
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

# Make the application use the test engine before importing main.
from app.database import connection

connection.engine = test_engine

# Import the application after replacing the engine.
from app.main import app
from app.database.connection import Base, get_db
from app.database.models import User
from app.services.auth_service import hash_password


TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False
)

@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Reset rate-limit counters between tests."""
    limiter._storage.reset()
    yield
    limiter._storage.reset()


@pytest.fixture
def db_session():
    """
    Provide a clean database for each test.
    """

    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(db_session):
    """
    Provide a FastAPI test client using the test database.
    """

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_admin(db_session):
    admin = User(
        name="Test Admin",
        email="admin@test.com",
        password_hash=hash_password("Admin@123"),
        role="admin",
        is_active=True
    )

    db_session.add(admin)
    db_session.flush()

    return admin


@pytest.fixture
def test_agent(db_session):
    agent = User(
        name="Test Agent",
        email="agent@test.com",
        password_hash=hash_password("Agent@123"),
        role="agent",
        is_active=True
    )

    db_session.add(agent)
    db_session.flush()

    return agent