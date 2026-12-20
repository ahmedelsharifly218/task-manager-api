import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "APP_OWNER": "Test Student"})
    return app.test_client()


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_create_and_list_task(client):
    created = client.post("/tasks", json={"title": "Finish the assignment"})
    assert created.status_code == 201
    assert created.get_json()["task"]["title"] == "Finish the assignment"

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert listed.get_json()["count"] == 1


def test_reject_task_without_title(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Temporary task"})
    task_id = created.get_json()["task"]["id"]
    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 200
    assert deleted.get_json()["deleted"]["id"] == task_id
