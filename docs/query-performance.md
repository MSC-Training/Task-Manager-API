# Query loading and request counts

The query counts below are captured by SQLAlchemy's
`before_cursor_execute` event in `tests/test_tasks.py` using three tasks, each
with one tag:

| Query pattern | SELECT statements |
|---|---:|
| Naive per-task tag lookup (N+1 shape) | 4 |
| `selectinload(Task.tags)` | 2 |
| `joinedload(Task.tags)` | 1 |
| `GET /tasks/` summary list | 2 |
| `GET /tasks/{id}` full detail | 2 |

The N+1 example performs one task query and then one tag query per task. In
async code, implicit lazy loading can also fail because attribute access cannot
await database I/O. `selectinload` avoids that by fetching the collection in a
second query. `joinedload` uses one join query, but duplicates task rows in the
SQL result when tasks have multiple tags, so ORM results must be deduplicated
with `unique()`.

The list endpoint selects only `id`, `title`, and `status`; the other query is
the total-count query. The full-detail endpoint loads tags explicitly with
`selectinload`. SQL statements are logged by the `sqlalchemy.engine` logger in
`database.py`.

