
-- ============================================
-- Task Manager Database - Learning Queries
-- ============================================

-- ============================================
-- 1. JOIN
-- ============================================

-- Retrieve task titles with their associated tag names.
SELECT
    tasks.title AS task_title,
    tags.name AS tag_name
FROM task_tags
JOIN tasks
    ON task_tags.task_id = tasks.id
JOIN tags
    ON task_tags.tag_id = tags.id;


-- ============================================
-- 2. CRUD Operations
-- ============================================

-- CREATE: Insert a new user.
INSERT INTO users (username, email)
VALUES ('khaled', 'khaled@example.com');

-- READ: Retrieve all users.
SELECT *
FROM users;

-- READ: Retrieve a specific user by ID.
SELECT username, email
FROM users
WHERE id = 4;

-- READ: Retrieve tasks with a specific status.
SELECT id, title, status
FROM tasks
WHERE status = 'pending';

-- READ: Retrieve pending tasks belonging to a specific user.
SELECT id, title, user_id, status
FROM tasks
WHERE user_id = 1
AND status = 'pending';

-- UPDATE: Change a user's username.
UPDATE users
SET username = 'khaled_jarrah'
WHERE id = 4;

-- DELETE: Remove a user by ID.
DELETE FROM users
WHERE id = 4;


-- ============================================
-- 3. Aggregate Functions
-- ============================================

-- COUNT: Count the total number of tasks.
SELECT COUNT(*) AS total_tasks
FROM tasks;

-- COUNT + GROUP BY: Count tasks for each user.
SELECT
    user_id,
    COUNT(*) AS total_tasks
FROM tasks
GROUP BY user_id;

-- AVG + Subquery: Calculate the average number of tasks per user.
SELECT AVG(task_count) AS avg_tasks_per_user
FROM (
    SELECT user_id, COUNT(*) AS task_count
    FROM tasks
    GROUP BY user_id
) AS user_task_counts;

-- COUNT + GROUP BY: Count tasks for each status.
SELECT
    status,
    COUNT(*) AS total_tasks
FROM tasks
GROUP BY status;

-- MIN and MAX: Retrieve the earliest and latest task creation dates.
SELECT
    MIN(created_at) AS first_task,
    MAX(created_at) AS latest_task
FROM tasks;

-- SUM: Calculate the sum of task IDs (for learning purposes only).
SELECT SUM(id) AS total_task_ids
FROM tasks;

-- ============================================
-- 4. Indexes and Query Execution Plans
-- ============================================

-- Create an index on the task status column.
-- Already created and tested in the database.
-- CREATE INDEX idx_tasks_status ON tasks(status);

-- Show indexes defined on the tasks table.
SHOW INDEX FROM tasks;

-- Examine the query execution plan.
EXPLAIN
SELECT *
FROM tasks
WHERE status = 'pending';

-- Analyze actual query execution.
EXPLAIN ANALYZE
SELECT *
FROM tasks
WHERE status = 'pending';

-- ============================================
-- 5. Transactions
-- ============================================

-- Start a new transaction.
START TRANSACTION;

-- Insert a test user.
INSERT INTO users (username, email)
VALUES ('rollback_user', 'rollback@example.com');

-- Cancel the transaction.
ROLLBACK;


-- Start another transaction.
START TRANSACTION;

-- Insert another test user.
INSERT INTO users (username, email)
VALUES ('commit_user', 'commit@example.com');

-- Save the transaction changes permanently.
COMMIT;
