from fastapi import FastAPI

app = FastAPI(
    title="Task Manager API",
    description="A REST API for managing tasks",
    version="1.0.0"
)


@app.get("/")
def root():
    """Return a welcome message to confirm that the API is running."""
    return {"message": "Task Manager API is running"}