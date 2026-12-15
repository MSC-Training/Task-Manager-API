# Task Manager API – Database Track

FastAPI task management API backed by MySQL 8, SQLAlchemy 2.x async sessions,
and Alembic migrations.

## Start the API

In PowerShell, copy the example environment file and replace `change-me` with a
local MySQL root password. Keep the password in `MYSQL_ROOT_PASSWORD` and
`DATABASE_URL` in sync.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m pip install -r requirements.txt
docker compose up -d
alembic upgrade head
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` to explore the API.

For the API, Alembic owns schema creation and updates. Do not run
`database/schema.sql` against the same database before applying migrations.
Use `schema.sql` and `seed.sql` for the raw-SQL learning exercise on a fresh
database.

## Raw SQL learning files

- [ERD](docs/erd.svg)
- Schema: `database/schema.sql`
- Sample data: `database/seed.sql`
- CRUD, joins, aggregates, transactions, and query plans: `database/queries.sql`
- Index measurements: [docs/index-results.md](docs/index-results.md)

To load the raw SQL schema and seed into the Compose database:

```powershell
Get-Content database/schema.sql | docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD"'
Get-Content database/seed.sql | docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" task_manager_db'
```

Run the index-removal comparison in `database/queries.sql` only against a
disposable database with representative data.

## API examples

Create a user:

```http
POST /users/
Content-Type: application/json

{"username":"Malk","email":"malk@example.com"}
```

Create a task and its tags:

```http
POST /tasks/
Content-Type: application/json

{"user_id":1,"title":"Learn SQLAlchemy","description":"Async ORM","is_done":false,"tag_names":["database","learning"]}
```

List tasks with filters and pagination:

```http
GET /tasks/?status=completed&tag=database&search=SQL&limit=20&offset=0
```

The list response is a summary with a total:

```json
{
  "items": [{"id": 1, "title": "Learn SQLAlchemy", "status": "completed"}],
  "total": 1,
  "limit": 20,
  "offset": 0
}
```

Get full task details, including tags:

```http
GET /tasks/1
```

Get a user's tasks:

```http
GET /users/1/tasks
```

Add tags to a task:

```http
POST /tasks/1/tags
Content-Type: application/json

{"names":["work","backend"]}
```

Update or delete a task with `PATCH /tasks/{id}` or `DELETE /tasks/{id}`.
For example:

```json
{"status":"completed"}
```

## Tests

Run the API tests against the isolated in-memory SQLite database:

```powershell
pytest -q
```

The MySQL schema integration test is opt-in. Set `MYSQL_TEST_DATABASE_URL` to a
separate MySQL test database that has been upgraded with Alembic, then run:

```powershell
pytest -q tests/test_mysql_schema.py
```

Do not point the integration test at a production database.

## Query performance

See [docs/query-performance.md](docs/query-performance.md) for measured query
counts for the task list, task detail, N+1 pattern, `selectinload`, and
`joinedload`.

## Project structure

![Project Structure and Workflow](./task-manager-api-flow.png)

