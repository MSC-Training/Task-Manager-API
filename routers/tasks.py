
from fastapi import APIRouter, status

from models.task import Task
from schemas.task import TaskCreate, TaskResponse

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
    return list(tasks.values())
