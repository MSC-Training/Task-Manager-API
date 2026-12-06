
from fastapi import APIRouter, status

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)
