
from pydantic import BaseModel


class TagResponse(BaseModel):
    """Schema for tag data returned by the API."""

    id: int
    name: str
