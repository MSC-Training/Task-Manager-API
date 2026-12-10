class Task:
    """
    Represents a task in the task management system.

    Stores the task ID, title, description, and completion status.
    """

    def __init__(
        self,
        id: int,
        title: str,
        description: str | None = None,
        is_done: bool = False
    ):
        """Initialize a task with its details."""
        self.id = id
        self.title = title
        self.description = description
        self.is_done = is_done
