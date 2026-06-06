import jwt
import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import JWT_ALGORITHM, JWT_SECRET
from app.database.session import get_db
from app.main import app
from app.models.payment import Base

TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_header():
    payload = {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_stripe():
    """Mock Stripe PaymentIntent.create to avoid real API calls."""
    counter = {"n": 0}

    def create_intent(**kwargs):
        counter["n"] += 1
        intent = MagicMock()
        intent.id = f"pi_test_{counter['n']}"
        intent.client_secret = f"pi_test_{counter['n']}_secret"
        return intent

    with patch("app.services.payment_service.stripe.PaymentIntent.create", side_effect=create_intent) as mock:
        yield mock
