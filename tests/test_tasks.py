import pytest
from fastapi.testclient import TestClient

from main import app
from routers import tasks as tasks_router

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_tasks():
    """Reset the in-memory task storage before each test."""
    tasks_router.tasks.clear()
    tasks_router.next_task_id = 1


def test_create_task():
    """Test creating a task and verify its response data and status code."""
    response = client.post(
        "/tasks/",
        json={
            "title": "Learn FastAPI",
            "description": "Practice CRUD",
            "is_done": False
        }
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["title"] == "Learn FastAPI"


def test_get_all_tasks():
    """Test retrieving all tasks stored in the API."""
    client.post("/tasks/", json={"title": "Task 1"})
    client.post("/tasks/", json={"title": "Task 2"})

    response = client.get("/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_task_by_id():
    """Test retrieving an existing task using its ID."""
    client.post("/tasks/", json={"title": "Learn Python"})

    response = client.get("/tasks/1")

    assert response.status_code == 200
    assert response.json()["title"] == "Learn Python"


def test_get_nonexistent_task():
    """Test that retrieving a nonexistent task returns a 404 response."""
    response = client.get("/tasks/999")

    assert response.status_code == 404


def test_update_task():
    """Test partially updating a task without changing other fields."""
    client.post("/tasks/", json={"title": "Old title"})

    response = client.patch(
        "/tasks/1",
        json={"is_done": True}
    )

    assert response.status_code == 200
    assert response.json()["is_done"] is True
    assert response.json()["title"] == "Old title"


def test_delete_task():
    """Test deleting an existing task and verify that it no longer exists."""
    client.post("/tasks/", json={"title": "Delete me"})

    response = client.delete("/tasks/1")

    assert response.status_code == 204

    get_response = client.get("/tasks/1")
    assert get_response.status_code == 404


def test_delete_nonexistent_task():
    """Test that deleting a nonexistent task returns a 404 response."""
    response = client.delete("/tasks/999")

    assert response.status_code == 404


def test_create_task_with_empty_title():
    """Test that creating a task with an empty title returns 422."""
    response = client.post(
        "/tasks/",
        json={"title": ""}
    )

    assert response.status_code == 422


def test_create_task_with_spaces_title():
    """Test that creating a task with a whitespace-only title returns 422."""
    response = client.post(
        "/tasks/",
        json={"title": "     "}
    )

    assert response.status_code == 422
