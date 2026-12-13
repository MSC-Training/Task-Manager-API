from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from database import get_db
from models.task import Task
from models.user import User
from schemas.task import TaskResponse
from schemas.user import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_data.email))

    if result.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Email already exists")

    user = User(
        username=user_data.username,
        email=user_data.email,
    )

    db.add(user)

    try:
        await db.commit()
        await db.refresh(user)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already exists",
        )

    return user


@router.get("/{user_id}/tasks", response_model=list[TaskResponse])
async def get_user_tasks(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    result = await db.execute(
        select(Task).options(selectinload(Task.tags)).where(Task.user_id == user_id)
    )
    tasks = result.scalars().all()
    return [
        TaskResponse(
            id=task.id,
            title=task.title,
            description=task.description,
            is_done=task.status == "completed",
            status=task.status,
            user_id=task.user_id,
            tags=[tag.name for tag in task.tags],
        )
        for task in tasks
    ]
