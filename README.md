
## API Usage Examples

### 1. Create a Task

**Request**

POST `/tasks/`

```json
{
  "title": "Learn FastAPI",
  "description": "Practice building REST APIs",
  "is_done": false
}
```

**Response — 201 Created**

```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "description": "Practice building REST APIs",
  "is_done": false
}
```

### 2. Get All Tasks

**Request**

GET `/tasks/`

**Response — 200 OK**

```json
[
  {
    "id": 1,
    "title": "Learn FastAPI",
    "description": "Practice building REST APIs",
    "is_done": false
  },
  {
    "id": 2,
    "title": "Learn Python",
    "description": "Practice Python basics",
    "is_done": true
  }
]
```

### 3. Get a Task by ID

**Request**

GET `/tasks/1`

**Response — 200 OK**

```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "description": "Practice building REST APIs",
  "is_done": false
}
```

**Response — 404 Not Found**

```json
{
  "detail": "Task not found"
}
```

### 4. Update a Task

**Request**

PATCH `/tasks/1`

```json
{
  "is_done": true
}
```

**Response — 200 OK**

```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "description": "Practice building REST APIs",
  "is_done": true
}
```

### 5. Delete a Task

**Request**

DELETE `/tasks/1`

**Response — 204 No Content**

The task is successfully deleted. No response body is returned.

**Response — 404 Not Found**

```json
{
  "detail": "Task not found"
}
```


## Project Structure

```text
Task-Manager-API/
│
├── main.py
├── models/
│   ├── __init__.py
│   └── task.py
├── schemas/
│   ├── __init__.py
│   └── task.py
├── routers/
│   ├── __init__.py
│   └── tasks.py
├── tests/
│   └── test_tasks.py
├── requirements.txt
├── .gitignore
└── README.md
```

### File Responsibilities and Hints

| File | Responsibility / Hint |
|---|---|
| `main.py` | Creates the FastAPI application and registers the tasks router. |
| `models/task.py` | Defines the Task class and its attributes. |
| `schemas/task.py` | Defines Pydantic schemas for input validation and API responses. |
| `routers/tasks.py` | Contains the five CRUD endpoints and in-memory task storage. |
| `tests/test_tasks.py` | Contains automated tests for API functionality and validation. |
| `requirements.txt` | Lists the Python dependencies required by the project. |
| `.gitignore` | Specifies files and folders Git should ignore. |
| `README.md` | Documents the project, installation, endpoints, and usage examples. |

### About `__init__.py` Files

The `__init__.py` files are placed inside the `models`, `schemas`, and `routers` directories.

**Hint:** They help organize these directories as Python packages and support importing their modules.
They can remain empty because this project does not require package initialization code.


### API Operation Hints

| Operation | Hint |
|---|---|
| Create Task | The API automatically generates a unique ID for each new task. |
| Get All Tasks | Returns all tasks currently stored in memory. |
| Get Task by ID | Retrieves a specific task using its ID. Returns 404 if the task does not exist. |
| Update Task | Uses PATCH to update only the fields provided by the client. |
| Delete Task | Removes the selected task from memory. Returns 404 if the task does not exist. |

### Validation and Error Handling

- Titles must contain at least one non-whitespace character.
- Task titles must not exceed 100 characters.
- Invalid request data returns `422 Unprocessable Entity`.
- Requests for non-existent tasks return `404 Not Found`.
- Successful task creation returns `201 Created`.
- Successful task deletion returns `204 No Content`.
