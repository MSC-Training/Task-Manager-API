
from pydantic import BaseModel, Field, field_validator


class TaskCreate(BaseModel):
    """
    Schema for creating a new task.

    Validates the task title and defines optional
    description and completion status.
    """
    title: str = Field(min_length=1, max_length=100)
    description: str | None = None
    is_done: bool = False

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        """
        Validates the task title.

        Rejects titles containing only whitespace
        and removes leading and trailing spaces.
        """
        if not value.strip():
            raise ValueError("Title cannot contain only spaces")
        return value.strip()


class TaskUpdate(BaseModel):
    """
    Schema for partially updating an existing task.

    All fields are optional so the client can update
    only the fields it provides.
    """
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    is_done: bool | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        """
        Validates the task title.

        Rejects titles containing only whitespace
        and removes leading and trailing spaces.
        """
        if value is not None and not value.strip():
            raise ValueError("Title cannot contain only spaces")
        return value.strip() if value is not None else None


class TaskResponse(BaseModel):
    """
    Schema defining the structure of task data
    returned by the API.
    """
    id: int
    title: str
    description: str | None
    is_done: bool
