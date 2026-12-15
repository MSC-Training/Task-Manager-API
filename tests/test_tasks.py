
import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import joinedload, lazyload, selectinload
from sqlalchemy.pool import StaticPool

from database import get_db
from main import app
from models import Base, Tag, Task, User, task_tags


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
        client.session_factory = SessionLocal
        client.engine = engine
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


def test_update_nonexistent_task(db_setup):
    response = db_setup.patch("/tasks/999", json={"title": "Updated"})

    assert response.status_code == 404


def test_task_and_user_routes_return_404_for_missing_records(db_setup):
    create_task = db_setup.post(
        "/tasks/",
        json={"title": "Orphan task", "user_id": 999},
    )
    user_tasks = db_setup.get("/users/999/tasks")
    add_tags = db_setup.post("/tasks/999/tags", json={"names": ["work"]})

    assert create_task.status_code == 404
    assert user_tasks.status_code == 404
    assert add_tags.status_code == 404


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


def test_update_task_status_and_reject_invalid_status(db_setup):
    created = db_setup.post(
        "/tasks/",
        json={"title": "Status task", "user_id": DEFAULT_USER_ID},
    )
    task_id = created.json()["id"]

    updated = db_setup.patch(f"/tasks/{task_id}", json={"status": "completed"})
    invalid = db_setup.patch(f"/tasks/{task_id}", json={"status": "invalid"})
    conflicting = db_setup.patch(
        f"/tasks/{task_id}",
        json={"status": "completed", "is_done": True},
    )
    invalid_filter = db_setup.get("/tasks/?status=invalid")

    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"
    assert updated.json()["is_done"] is True
    assert invalid.status_code == 422
    assert conflicting.status_code == 422
    assert invalid_filter.status_code == 422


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


def test_get_task_includes_tags(db_setup):
    created = db_setup.post(
        "/tasks/",
        json={
            "title": "Tagged detail",
            "description": "Full task response",
            "user_id": DEFAULT_USER_ID,
            "tag_names": ["database", "work"],
        },
    )

    response = db_setup.get(f"/tasks/{created.json()['id']}")

    assert response.status_code == 200
    assert response.json()["description"] == "Full task response"
    assert response.json()["tags"] == ["database", "work"]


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


def test_task_list_paginates_and_returns_summary_fields(db_setup):
    for title in ("First task", "Second task", "Third task"):
        db_setup.post(
            "/tasks/",
            json={"title": title, "user_id": DEFAULT_USER_ID},
        )

    response = db_setup.get("/tasks/?limit=1&offset=1")
    too_many = db_setup.get("/tasks/?limit=101")

    assert response.status_code == 200
    assert response.json()["total"] == 3
    assert response.json()["limit"] == 1
    assert response.json()["offset"] == 1
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["title"] == "Second task"
    assert set(response.json()["items"][0]) == {"id", "title", "status"}
    assert too_many.status_code == 422


def test_request_and_relationship_loading_query_counts(db_setup):
    task_ids = []
    for index in range(3):
        created = db_setup.post(
            "/tasks/",
            json={
                "title": f"Query count task {index}",
                "user_id": DEFAULT_USER_ID,
                "tag_names": [f"query-tag-{index}"],
            },
        )
        task_ids.append(created.json()["id"])

    statements = []

    def record_select(connection, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    event.listen(db_setup.engine.sync_engine, "before_cursor_execute", record_select)

    async def load_tasks(loader, n_plus_one=False):
        async with db_setup.session_factory() as session:
            result = await session.execute(
                select(Task).options(loader).order_by(Task.id)
            )
            tasks = result.scalars().unique().all()
            if n_plus_one:
                for task in tasks:
                    await session.execute(
                        select(Tag)
                        .join(task_tags, Tag.id == task_tags.c.tag_id)
                        .where(task_tags.c.task_id == task.id)
                    )

    try:
        list_response = db_setup.get("/tasks/")
        list_query_count = len(statements)
        statements.clear()

        detail_response = db_setup.get(f"/tasks/{task_ids[0]}")
        detail_query_count = len(statements)
        statements.clear()

        db_setup.portal.call(load_tasks, lazyload(Task.tags), True)
        n_plus_one_query_count = len(statements)
        statements.clear()

        db_setup.portal.call(load_tasks, selectinload(Task.tags))
        selectinload_query_count = len(statements)
        statements.clear()

        db_setup.portal.call(load_tasks, joinedload(Task.tags))
        joinedload_query_count = len(statements)
    finally:
        event.remove(
            db_setup.engine.sync_engine,
            "before_cursor_execute",
            record_select,
        )

    assert list_response.status_code == 200
    assert detail_response.status_code == 200
    assert list_query_count == 2
    assert detail_query_count == 2
    assert n_plus_one_query_count == 4
    assert selectinload_query_count == 2
    assert joinedload_query_count == 1


def test_task_list_query_uses_column_projection(db_setup):
    db_setup.post(
        "/tasks/",
        json={
            "title": "Projected task",
            "description": "Should not be selected in the list query",
            "user_id": DEFAULT_USER_ID,
            "tag_names": ["projection"],
        },
    )
    selected_columns = []

    def record_select(connection, cursor, statement, parameters, context, executemany):
        normalized = statement.upper()
        if "SELECT TASKS.ID, TASKS.TITLE, TASKS.STATUS" in normalized:
            selected_columns.append(statement)

    event.listen(db_setup.engine.sync_engine, "before_cursor_execute", record_select)
    try:
        response = db_setup.get("/tasks/")
    finally:
        event.remove(
            db_setup.engine.sync_engine,
            "before_cursor_execute",
            record_select,
        )

    assert response.status_code == 200
    assert len(selected_columns) == 1
    query = selected_columns[0].upper()
    assert "TASKS.ID" in query
    assert "TASKS.TITLE" in query
    assert "TASKS.STATUS" in query
    assert "TASKS.DESCRIPTION" not in query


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


def test_create_task_rolls_back_task_and_tags_when_commit_fails(db_setup, monkeypatch):
    async def fail_refresh(self, instance, attribute_names=None, **kwargs):
        raise RuntimeError("simulated failure after database writes")

    monkeypatch.setattr(AsyncSession, "refresh", fail_refresh)

    with pytest.raises(RuntimeError, match="simulated failure after database writes"):
        db_setup.post(
            "/tasks/",
            json={
                "title": "Must roll back",
                "user_id": DEFAULT_USER_ID,
                "tag_names": ["transaction-test"],
            },
        )

    async def count_persisted_records():
        async with db_setup.session_factory() as session:
            tasks = await session.scalar(select(func.count()).select_from(Task))
            tags = await session.scalar(select(func.count()).select_from(Tag))
            return tasks, tags

    task_count, tag_count = db_setup.portal.call(count_persisted_records)

    assert task_count == 0
    assert tag_count == 0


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

