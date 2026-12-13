-- Insert sample users.
INSERT INTO users (username, email)
VALUES
    ('malk', 'malk@example.com'),
    ('ahmad', 'ahmad@example.com'),
    ('sara', 'sara@example.com');

-- Insert sample tasks.
INSERT INTO tasks (user_id, title, description, status, due_date)
VALUES
    (1, 'Learn SQL', 'Practice SQL queries and relationships', 'in_progress', '2026-12-20 18:00:00'),
    (1, 'Build FastAPI project', 'Connect FastAPI with MySQL', 'pending', '2026-12-25 18:00:00'),
    (2, 'Study Python', 'Review Python fundamentals', 'completed', '2026-12-15 12:00:00'),
    (3, 'Learn Docker', 'Practice Docker and Docker Compose', 'pending', '2026-12-22 15:00:00');

-- Insert sample tags.
INSERT INTO tags (name)
VALUES
    ('Backend'),
    ('Database'),
    ('Python'),
    ('Docker'),
    ('Learning');

-- Link tasks with tags.
INSERT INTO task_tags (task_id, tag_id)
VALUES
    (1, 2),
    (1, 5),
    (2, 1),
    (2, 2),
    (3, 3),
    (4, 4),
    (4, 5);
    