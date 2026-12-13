
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    """Schema for creating a new user."""

    username: str = Field(min_length=1, max_length=100)
    email: EmailStr

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        """Reject whitespace-only usernames and trim surrounding spaces."""
        if not value.strip():
            raise ValueError("Username cannot contain only spaces")
        return value.strip()


class UserResponse(BaseModel):
    """Schema for user data returned by the API."""

    id: int
    username: str
    email: EmailStr
