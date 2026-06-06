import jwt
import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import JWT_ALGORITHM, JWT_SECRET
from app.database.session import get_db
from app.main import app
from app.models.product import Base

# In-memory SQLite for tests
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
    """Create all tables before each test, drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_header():
    """Valid JWT auth header."""
    payload = {
        "sub": "1",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def expired_header():
    """Expired JWT auth header."""
    payload = {
        "sub": "1",
        "exp": datetime.now(timezone.utc) - timedelta(hours=1),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def category(client, auth_header):
    """Create and return a category for product tests."""
    resp = client.post(
        "/categories",
        json={"name": "Electronics", "description": "Electronic devices"},
        headers=auth_header,
    )
    return resp.json()


@pytest.fixture
def product(client, auth_header, category):
    """Create and return a product for tests."""
    resp = client.post(
        "/products",
        json={
            "name": "iPhone 16",
            "description": "Latest Apple phone",
            "price": 999.99,
            "stock": 50,
            "category_id": category["id"],
        },
        headers=auth_header,
    )
    return resp.json()
