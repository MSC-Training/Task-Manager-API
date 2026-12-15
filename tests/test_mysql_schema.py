import os
import uuid

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError


MYSQL_TEST_DATABASE_URL = os.getenv("MYSQL_TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not MYSQL_TEST_DATABASE_URL,
    reason="Set MYSQL_TEST_DATABASE_URL to run MySQL integration checks.",
)


def test_mysql_schema_defaults_and_status_check():
    engine = create_engine(MYSQL_TEST_DATABASE_URL)
    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                revision = connection.scalar(
                    text("SELECT version_num FROM alembic_version")
                )
                assert revision

                defaults = connection.execute(
                    text(
                        """
                        SELECT TABLE_NAME, COLUMN_NAME, COLUMN_DEFAULT
                        FROM information_schema.COLUMNS
                        WHERE TABLE_SCHEMA = DATABASE()
                          AND (
                            COLUMN_NAME = 'created_at'
                            OR (TABLE_NAME = 'tasks' AND COLUMN_NAME = 'status')
                          )
                        """
                    )
                ).all()
                defaults_by_column = {
                    (table, column): str(default).lower().strip("'`")
                    for table, column, default in defaults
                }

                for table in ("users", "tasks", "tags"):
                    assert defaults_by_column[(table, "created_at")].startswith(
                        "current_timestamp"
                    )
                assert defaults_by_column[("tasks", "status")] == "pending"

                check_constraint = connection.scalar(
                    text(
                        """
                        SELECT COUNT(*)
                        FROM information_schema.CHECK_CONSTRAINTS
                        WHERE CONSTRAINT_SCHEMA = DATABASE()
                          AND CONSTRAINT_NAME = 'chk_tasks_status'
                        """
                    )
                )
                assert check_constraint == 1

                email = f"schema-test-{uuid.uuid4().hex}@example.com"
                result = connection.execute(
                    text(
                        "INSERT INTO users (username, email) "
                        "VALUES (:username, :email)"
                    ),
                    {"username": "schema test", "email": email},
                )
                user_id = result.lastrowid
                task = connection.execute(
                    text("INSERT INTO tasks (user_id, title) VALUES (:user_id, :title)"),
                    {"user_id": user_id, "title": "server defaults test"},
                )
                status, created_at = connection.execute(
                    text(
                        "SELECT status, created_at FROM tasks WHERE id = :task_id"
                    ),
                    {"task_id": task.lastrowid},
                ).one()
                assert status == "pending"
                assert created_at is not None

                with pytest.raises(OperationalError) as error:
                    with connection.begin_nested():
                        connection.execute(
                            text(
                                "INSERT INTO tasks (user_id, title, status) "
                                "VALUES (:user_id, :title, :status)"
                            ),
                            {
                                "user_id": user_id,
                                "title": "invalid status test",
                                "status": "invalid",
                            },
                        )
                assert error.value.orig.args[0] == 3819
            finally:
                if transaction.is_active:
                    transaction.rollback()
    finally:
        engine.dispose()

