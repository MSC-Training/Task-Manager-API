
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
-- 2. Users CRUD Operations
-- ============================================

-- CREATE: Insert a new user.
INSERT INTO users (username, email)
VALUES ('khaled', 'khaled@example.com');

-- Save the ID of the newly inserted user.
SET @user_id = LAST_INSERT_ID();

-- READ: Retrieve all users.
SELECT *
FROM users;

-- READ: Retrieve the inserted user.
SELECT username, email
FROM users
WHERE id = @user_id;

-- READ: Retrieve tasks with a specific status.
SELECT id, title, status
FROM tasks
WHERE status = 'pending';

-- READ: Retrieve pending tasks belonging to a specific user.
SELECT id, title, user_id, status
FROM tasks
WHERE user_id = @user_id
AND status = 'pending';

-- UPDATE: Change the user's username.
UPDATE users
SET username = 'khaled_jarrah'
WHERE id = @user_id;

-- DELETE: Remove the user by ID.
-- This also deletes the user's tasks because of ON DELETE CASCADE.
DELETE FROM users
WHERE id = @user_id;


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

-- AVG + Subquery: Calculate the average number
-- of tasks per user, including users with zero tasks.
SELECT AVG(task_count) AS avg_tasks_per_user
FROM (
    SELECT
        u.id,
        COUNT(t.id) AS task_count
    FROM users u
    LEFT JOIN tasks t
        ON t.user_id = u.id
    GROUP BY u.id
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

-- Show indexes defined on the tasks table.
-- The existing index is ix_tasks_user_id.
SHOW INDEX FROM tasks;

-- Status query plan (the user_id index does not optimize this filter).
EXPLAIN
SELECT *
FROM tasks
WHERE status = 'pending';

EXPLAIN ANALYZE
SELECT *
FROM tasks
WHERE status = 'pending';

-- Compare plans in a disposable database with representative task rows.
-- This temporarily removes and then restores the user_id index.
DROP INDEX ix_tasks_user_id ON tasks;
EXPLAIN ANALYZE
SELECT id, title, status
FROM tasks
WHERE user_id = 1;

CREATE INDEX ix_tasks_user_id ON tasks(user_id);
EXPLAIN ANALYZE
SELECT id, title, status
FROM tasks
WHERE user_id = 1;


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


-- Create a user and their first task in one transaction.
START TRANSACTION;

INSERT INTO users (username, email)
VALUES ('transaction_user', 'transaction@example.com');

SET @new_user_id = LAST_INSERT_ID();

INSERT INTO tasks (user_id, title, description, status)
VALUES (
    @new_user_id,
    'First task',
    'Created in the same transaction',
    'pending'
);

COMMIT;


-- Roll back a user and task created together.
START TRANSACTION;

INSERT INTO users (username, email)
VALUES ('rolled_back_user', 'rolled-back@example.com');

SET @rollback_user_id = LAST_INSERT_ID();

INSERT INTO tasks (user_id, title, status)
VALUES (
    @rollback_user_id,
    'This task will be rolled back',
    'pending'
);

ROLLBACK;


-- ============================================
-- 6. Tasks CRUD Operations
-- ============================================

-- CREATE: Insert a new task for the previously created user.
INSERT INTO tasks (user_id, title, description, status)
VALUES (
    @user_id,
    'Test API task',
    'Task created for SQL CRUD testing',
    'pending'
);

-- Save the ID of the newly inserted task.
SET @task_id = LAST_INSERT_ID();

-- READ: Retrieve all tasks.
SELECT *
FROM tasks;

-- READ: Retrieve the inserted task by its ID.
SELECT *
FROM tasks
WHERE id = @task_id;

-- UPDATE: Partially update the task.
UPDATE tasks
SET title = 'Updated API task'
WHERE id = @task_id;

-- DELETE: Remove the task created above.
DELETE FROM tasks
WHERE id = @task_id;


-- ============================================
-- 7. Owners and Aggregate Queries
-- ============================================

-- List every task with its owner's name.
SELECT
    t.id,
    t.title,
    u.username AS owner_name
FROM tasks t
JOIN users u
    ON u.id = t.user_id;

-- Find users who have no tasks.
SELECT
    u.id,
    u.username
FROM users u
LEFT JOIN tasks t
    ON t.user_id = u.id
WHERE t.id IS NULL;

-- Count completed and not-completed tasks per user.
SELECT
    u.id,
    u.username,
    SUM(
        CASE
            WHEN t.status = 'completed' THEN 1
            ELSE 0
        END
    ) AS completed_tasks,
    SUM(
        CASE
            WHEN t.id IS NOT NULL AND t.status <> 'completed' THEN 1
            ELSE 0
        END
    ) AS not_completed_tasks
FROM users u
LEFT JOIN tasks t
    ON t.user_id = u.id
GROUP BY u.id, u.username;

-- Find all tasks with a given tag (three-table join).
SELECT
    t.id,
    t.title,
    tg.name AS tag_name
FROM tasks t
JOIN task_tags tt
    ON tt.task_id = t.id
JOIN tags tg
    ON tg.id = tt.tag_id
WHERE tg.name = 'Database';

