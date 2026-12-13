
import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from database import get_db
from main import app
from models import Base, User


DEFAULT_USER_ID = 1


@pytest.fixture()
def db_setup():
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

    async def init():
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        async with SessionLocal() as session:
            session.add(
                User(
                    id=DEFAULT_USER_ID,
                    username="default",
                    email="default@example.com",
                )
            )
            await session.commit()

    asyncio.run(init())

    async def override_get_db():
        async with SessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()

    async def dispose():
        await engine.dispose()

    asyncio.run(dispose())


def test_create_task(db_setup):
    response = db_setup.post(
        "/tasks/",
        json={
            "title": "Learn FastAPI",
            "description": "Practice CRUD",
            "is_done": False,
            "user_id": DEFAULT_USER_ID,
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Learn FastAPI"
    assert response.json()["is_done"] is False
    assert response.json()["user_id"] == DEFAULT_USER_ID


def test_get_all_tasks(db_setup):
    db_setup.post(
        "/tasks/",
        json={"title": "Task 1", "user_id": DEFAULT_USER_ID},
    )
    db_setup.post(
        "/tasks/",
        json={"title": "Task 2", "user_id": DEFAULT_USER_ID},
    )

    response = db_setup.get("/tasks/")

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert len(response.json()["items"]) == 2


def test_get_task_by_id(db_setup):
    created = db_setup.post(
        "/tasks/",
        json={"title": "Learn Python", "user_id": DEFAULT_USER_ID},
    )

    task_id = created.json()["id"]
    response = db_setup.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Learn Python"


def test_get_nonexistent_task(db_setup):
    assert db_setup.get("/tasks/999").status_code == 404


def test_update_task(db_setup):
    created = db_setup.post(
        "/tasks/",
        json={"title": "Old title", "user_id": DEFAULT_USER_ID},
    )

    task_id = created.json()["id"]
    response = db_setup.patch(
        f"/tasks/{task_id}",
        json={"is_done": True},
    )

    assert response.status_code == 200
    assert response.json()["is_done"] is True
    assert response.json()["title"] == "Old title"


def test_delete_task(db_setup):
    created = db_setup.post(
        "/tasks/",
        json={"title": "Delete me", "user_id": DEFAULT_USER_ID},
    )

    task_id = created.json()["id"]

    assert db_setup.delete(f"/tasks/{task_id}").status_code == 204
    assert db_setup.get(f"/tasks/{task_id}").status_code == 404


def test_delete_nonexistent_task(db_setup):
    assert db_setup.delete("/tasks/999").status_code == 404


def test_create_task_validation(db_setup):
    assert db_setup.post(
        "/tasks/",
        json={"title": "", "user_id": DEFAULT_USER_ID},
    ).status_code == 422

    assert db_setup.post(
        "/tasks/",
        json={"title": "     ", "user_id": DEFAULT_USER_ID},
    ).status_code == 422


def test_create_user_and_get_user_tasks(db_setup):
    user = db_setup.post(
        "/users/",
        json={"username": "Malk", "email": "malk@example.com"},
    )

    assert user.status_code == 201
    user_id = user.json()["id"]

    created = db_setup.post(
        "/tasks/",
        json={
            "title": "Database work",
            "user_id": user_id,
            "tag_names": ["work", "database"],
        },
    )

    assert created.status_code == 201
    assert created.json()["tags"] == ["work", "database"]

    tasks = db_setup.get(f"/users/{user_id}/tasks")

    assert tasks.status_code == 200
    assert len(tasks.json()) == 1


def test_filters_tags_pagination(db_setup):
    db_setup.post(
        "/tasks/",
        json={
            "title": "Write report",
            "user_id": DEFAULT_USER_ID,
            "tag_names": ["work"],
            "is_done": True,
        },
    )

    db_setup.post(
        "/tasks/",
        json={
            "title": "Buy groceries",
            "user_id": DEFAULT_USER_ID,
            "tag_names": ["home"],
        },
    )

    filtered = db_setup.get(
        "/tasks/?status=completed&tag=work&search=report&limit=10&offset=0"
    )

    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["title"] == "Write report"


def test_add_tags_to_task(db_setup):
    created = db_setup.post(
        "/tasks/",
        json={"title": "Tagged task", "user_id": DEFAULT_USER_ID},
    )

    task_id = created.json()["id"]

    response = db_setup.post(
        f"/tasks/{task_id}/tags",
        json={"names": ["backend", "database", "backend"]},
    )

    assert response.status_code == 200
    assert response.json()["tags"] == ["backend", "database"]


def test_create_user_with_duplicate_email(db_setup):
    user_data = {
        "username": "Malk",
        "email": "malk@example.com",
    }

    first_response = db_setup.post("/users/", json=user_data)
    second_response = db_setup.post("/users/", json=user_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Email already exists"

