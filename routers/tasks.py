from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models.tag import Tag
from models.task import Task
from models.user import User
from schemas.task import (
    TaskCreate,
    TaskStatus,
    TaskListResponse,
    TaskResponse,
    TaskSummary,
    TaskTagRequest,
    TaskUpdate,
)
from task_query_builder import TaskQueryBuilder

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def task_status(is_done: bool) -> str:
    return "completed" if is_done else "pending"


def response_tags(task: Task) -> list[str]:
    return [tag.name for tag in task.tags]


def task_to_response(task: Task) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        is_done=task.status == "completed",
        status=task.status,
        user_id=task.user_id,
        tags=response_tags(task),
    )


async def get_tags(db: AsyncSession, names: list[str]) -> list[Tag]:
    tags: list[Tag] = []
    for name in dict.fromkeys(names):
        cleaned = name.strip()
        if not cleaned:
            continue
        result = await db.execute(select(Tag).where(Tag.name == cleaned))
        tag = result.scalar_one_or_none()
        if tag is None:
            tag = Tag(name=cleaned)
            db.add(tag)
            await db.flush()
        if tag not in tags:
            tags.append(tag)
    return tags


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task_data: TaskCreate, db: AsyncSession = Depends(get_db)):
    owner = await db.get(User, task_data.user_id)
    if owner is None:
        raise HTTPException(status_code=404, detail="User not found")

    try:
        async with db.begin_nested():
            task = Task(
                user_id=task_data.user_id,
                title=task_data.title,
                description=task_data.description,
                status=task_status(task_data.is_done),
                tags=await get_tags(db, task_data.tag_names),
            )
            db.add(task)
            await db.flush()
            await db.refresh(task, attribute_names=["tags"])
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    return task_to_response(task)


@router.get("/", response_model=TaskListResponse)
async def get_all_tasks(
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    tag: str | None = None,
    search: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    builder = TaskQueryBuilder()
    if status_filter:
        builder.with_status(status_filter)
    if tag:
        builder.with_tag(tag)
    if search:
        builder.search(search)

    statement = builder.build()
    count_statement = select(func.count(func.distinct(Task.id))).select_from(Task)
    if status_filter:
        count_statement = count_statement.where(Task.status == status_filter)
    if tag:
        count_statement = (
            count_statement.join(Task.tags)
            .where(Tag.name == tag)
        )
    if search:
        count_statement = count_statement.where(
            Task.title.ilike(f"%{search}%") | Task.description.ilike(f"%{search}%")
        )

    total_result = await db.execute(count_statement)
    total = total_result.scalar_one()
    statement = statement.order_by(Task.id)

    result = await db.execute(statement.limit(limit).offset(offset))
    tasks = result.scalars().unique().all()
    return TaskListResponse(
        items=[
            TaskSummary(id=task.id, title=task.title, status=task.status)
            for task in tasks
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Task).options(selectinload(Task.tags)).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_to_response(task)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
):
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_data.model_dump(exclude_unset=True)
    if "is_done" in update_data:
        task.status = task_status(update_data["is_done"])
        update_data.pop("is_done")
    for field, value in update_data.items():
        setattr(task, field, value)

    try:
        await db.commit()
        await db.refresh(task, attribute_names=["tags"])
    except Exception:
        await db.rollback()
        raise
    return task_to_response(task)


@router.post("/{task_id}/tags", response_model=TaskResponse)
async def add_tags(
    task_id: int,
    tag_data: TaskTagRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Task).options(selectinload(Task.tags)).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    try:
        async with db.begin_nested():
            for tag in await get_tags(db, tag_data.names):
                if tag not in task.tags:
                    task.tags.append(tag)
            await db.flush()
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    await db.refresh(task, attribute_names=["tags"])
    return task_to_response(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    await db.delete(task)
    await db.commit()
