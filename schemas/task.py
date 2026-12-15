
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


TaskStatus = Literal["pending", "in_progress", "completed"]


class TaskCreate(BaseModel):
    """Schema for creating a new task."""

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    is_done: bool = False
    user_id: int
    tag_names: list[str] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        """Reject empty titles and remove surrounding whitespace."""
        if not value.strip():
            raise ValueError("Title cannot contain only spaces")
        return value.strip()


class TaskUpdate(BaseModel):
    """Schema for partially updating an existing task."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    is_done: bool | None = None
    status: TaskStatus | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str:
        """Reject null or whitespace-only titles when provided."""
        if value is None or not value.strip():
            raise ValueError("Title cannot be empty")
        return value.strip()

    @field_validator("is_done", "status")
    @classmethod
    def reject_null_values(cls, value):
        """Reject null values when update fields are explicitly provided."""
        if value is None:
            raise ValueError("This field cannot be null")
        return value

    @model_validator(mode="after")
    def validate_update_fields(self):
        """Prevent conflicting completion status fields."""
        if {"is_done", "status"}.issubset(self.model_fields_set):
            raise ValueError("Provide either 'is_done' or 'status', not both")
        return self


class TaskResponse(BaseModel):
    """Schema defining the structure of task data returned by the API."""

    id: int
    title: str
    description: str | None
    is_done: bool
    status: str
    user_id: int
    tags: list[str] = Field(default_factory=list)


class TaskSummary(BaseModel):
    id: int
    title: str
    status: str


class TaskListResponse(BaseModel):
    items: list[TaskSummary]
    total: int
    limit: int
    offset: int


class TaskTagRequest(BaseModel):
    names: list[str] = Field(min_length=1)

