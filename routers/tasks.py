from fastapi import APIRouter, HTTPException, status
from models.task import Task
from schemas.task import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)

# In-memory storage
tasks = {}
next_task_id = 1


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(task_data: TaskCreate):
    """Create a new task and store it in memory."""
    global next_task_id

    new_task = Task(
        id=next_task_id,
        title=task_data.title,
        description=task_data.description,
        is_done=task_data.is_done
    )

    tasks[next_task_id] = new_task
    next_task_id += 1

    return new_task


@router.get(
    "/",
    response_model=list[TaskResponse]
)
def get_all_tasks():
    """Retrieve all tasks stored in memory."""
    return list(tasks.values())


@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
def get_task(task_id: int):
    """Retrieve a task by its ID or return 404 if not found."""
    task = tasks.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


@router.patch(
    "/{task_id}",
    response_model=TaskResponse
)
def update_task(task_id: int, task_data: TaskUpdate):
    """Partially update an existing task using the provided fields."""
    task = tasks.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    update_data = task_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task(task_id: int):
    """Delete a task by its ID or return 404 if not found."""
    task = tasks.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    del tasks[task_id]

    return None
