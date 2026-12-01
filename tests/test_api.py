from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )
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
    test_engine.dispose()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_project_and_task_workflow(client):
    project_response = client.post(
        "/projects",
        json={
            "name": "Demo Project",
            "description": "Test project",
            "owner": "Project Manager",
            "start_date": "2026-12-01",
            "target_end_date": "2027-03-31",
        },
    )
    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    task_response = client.post(
        f"/projects/{project_id}/tasks",
        json={
            "title": "Build API",
            "assigned_to": "Developer A",
            "priority": "High",
            "due_date": (date.today() + timedelta(days=3)).isoformat(),
        },
    )
    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    analytics = client.get(f"/projects/{project_id}/analytics")
    assert analytics.status_code == 200
    assert analytics.json()["total_tasks"] == 1
    assert analytics.json()["completion_percentage"] == 0

    risks = client.get(f"/projects/{project_id}/risks")
    assert risks.status_code == 200
    assert risks.json()["total_risks"] >= 1

    update = client.patch(
        f"/tasks/{task_id}",
        json={"status": "Completed"},
    )
    assert update.status_code == 200
    assert update.json()["status"] == "Completed"

    updated_risks = client.get(f"/projects/{project_id}/risks")
    assert updated_risks.status_code == 200
    assert updated_risks.json()["total_risks"] == 0


def test_missing_project_returns_404(client):
    response = client.get("/projects/99999")
    assert response.status_code == 404


def test_invalid_task_status_is_rejected(client):
    project = client.post(
        "/projects",
        json={"name": "Validation Project", "owner": "Manager"},
    ).json()

    response = client.post(
        f"/projects/{project['id']}/tasks",
        json={"title": "Test task", "priority": "Urgent"},
    )
    assert response.status_code == 422
