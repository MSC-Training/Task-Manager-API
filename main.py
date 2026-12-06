from fastapi import FastAPI
from routers.tasks import router as tasks_router

app = FastAPI(
    title="Task Manager API",
    description="A REST API for managing tasks",
    version="1.0.0"
)

# Register the tasks router with the FastAPI application.
app.include_router(tasks_router)

@app.get("/")
def root():
    """Return a welcome message to confirm that the API is running."""
    return {"message": "Task Manager API is running"}