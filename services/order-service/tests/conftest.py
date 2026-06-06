import jwt
import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import JWT_ALGORITHM, JWT_SECRET
from app.database.session import get_db
from app.main import app
from app.models.order import Base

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
def sample_order(client, auth_header):
    resp = client.post(
        "/orders",
        json={
            "items": [
                {"product_id": 1, "product_name": "iPhone 16", "price": 999.99, "quantity": 1},
                {"product_id": 2, "product_name": "Case", "price": 29.99, "quantity": 2},
            ],
            "shipping_address": "123 Main St, City, Country",
        },
        headers=auth_header,
    )
    return resp.json()
