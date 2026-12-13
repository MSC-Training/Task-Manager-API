
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import Select

from models.tag import Tag
from models.task import Task
from schemas.task import TaskStatus


class TaskQueryBuilder:
    """Build task queries by chaining filters."""

    def __init__(self) -> None:
        self._statement: Select[tuple[Task]] = (
            select(Task).options(selectinload(Task.tags))
        )

    def with_status(self, status: TaskStatus) -> "TaskQueryBuilder":
        """Filter tasks by status."""
        self._statement = self._statement.where(Task.status == status)
        return self

    def with_tag(self, tag_name: str) -> "TaskQueryBuilder":
        """Filter tasks by tag name."""
        self._statement = (
            self._statement.join(Task.tags)
            .where(Tag.name == tag_name)
        )
        return self

    def search(self, text: str) -> "TaskQueryBuilder":
        """Search tasks by title or description."""
        self._statement = self._statement.where(
            Task.title.ilike(f"%{text}%")
            | Task.description.ilike(f"%{text}%")
        )
        return self

    def build(self) -> Select[tuple[Task]]:
        """Return the constructed SQL statement."""
        return self._statement
