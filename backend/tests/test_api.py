
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

import app.main as main_module


# Create an isolated test database
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# 1. Test root endpoint
def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "SignalDesk API is running successfully"
    )


# 2. Test health endpoint
def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# 3. Test issue creation
def test_create_issue(client, monkeypatch):
    monkeypatch.setattr(
        main_module,
        "predict_issue",
        lambda description: {
            "category": "Authentication",
            "confidence": 0.95
        }
    )

    response = client.post(
        "/issues",
        json={
            "title": "Unable to login",
            "description": "I cannot access my account"
        }
    )

    assert response.status_code == 200
    assert response.json()["category"] == "Authentication"
    assert response.json()["confidence"] == 0.95


# 4. Test retrieving all issues
def test_get_issues(client):
    response = client.get("/issues")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# 5. Test pagination
def test_pagination(client):
    response = client.get("/issues?skip=0&limit=10")

    assert response.status_code == 200


# 6. Test invalid pagination
@pytest.mark.parametrize(
    "params",
    [
        {"skip": -1, "limit": 10},
        {"skip": 0, "limit": 0},
        {"skip": 0, "limit": 101}
    ]
)
def test_invalid_pagination(client, params):
    response = client.get("/issues", params=params)

    assert response.status_code == 422


# 7. Test issue not found
def test_issue_not_found(client):
    response = client.get("/issues/99999")

    assert response.status_code == 404


# 8. Test updating an issue
def test_update_issue(client, monkeypatch):
    monkeypatch.setattr(
        main_module,
        "predict_issue",
        lambda description: {
            "category": "Authentication",
            "confidence": 0.95
        }
    )

    created = client.post(
        "/issues",
        json={
            "title": "Login problem",
            "description": "Unable to login"
        }
    )

    issue_id = created.json()["id"]

    response = client.patch(
        f"/issues/{issue_id}",
        json={
            "priority": "High",
            "status": "In Progress"
        }
    )

    assert response.status_code == 200
    assert response.json()["priority"] == "High"
    assert response.json()["status"] == "In Progress"
