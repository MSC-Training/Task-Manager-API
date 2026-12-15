# Index result note

The comparison used MySQL 8.0.46 and a temporary table named `tasks` so the real
database and its index were not changed. The table contained 100,000 rows split
evenly across 1,000 `user_id` values (100 rows for `user_id = 42`). Both runs
used the same query:

```sql
EXPLAIN ANALYZE
SELECT id, title, status
FROM tasks
WHERE user_id = 42;
```

Before creating `ix_tasks_user_id`, MySQL scanned all 100,000 rows. The
`EXPLAIN ANALYZE` output reported an actual table-scan time of about 0.34–20.5
ms, followed by filtering to 100 rows (overall about 1.3–25.5 ms).

After creating the index:

```sql
CREATE INDEX ix_tasks_user_id ON tasks(user_id);
```

MySQL used an index lookup and read 100 matching rows. The observed lookup time
was about 0.35–0.55 ms. Timings are specific to this local run; the important
result is the plan changing from a full table scan to an index lookup for a
selective `user_id` filter. With a very small table, MySQL may still prefer a
table scan.

