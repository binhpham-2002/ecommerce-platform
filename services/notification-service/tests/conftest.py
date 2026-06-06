import jwt
import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.core.config import JWT_ALGORITHM, JWT_SECRET
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_header():
    payload = {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def mock_smtp():
    with patch("app.services.email_service.smtplib.SMTP") as mock:
        yield mock
