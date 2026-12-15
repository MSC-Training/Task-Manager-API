"""fix database server defaults and constraints

Revision ID: 2ede218f0a70
Revises: 20261213_001
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '2ede218f0a70'
down_revision: Union[str, None] = '20261213_001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "users",
        "created_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
        server_default=sa.text("CURRENT_TIMESTAMP"),
    )
    op.alter_column(
        "tasks",
        "status",
        existing_type=sa.String(length=20),
        existing_nullable=False,
        server_default=sa.text("'pending'"),
    )
    op.alter_column(
        "tasks",
        "created_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
        server_default=sa.text("CURRENT_TIMESTAMP"),
    )
    op.alter_column(
        "tags",
        "created_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
        server_default=sa.text("CURRENT_TIMESTAMP"),
    )
    op.create_check_constraint(
        "chk_tasks_status",
        "tasks",
        "status IN ('pending', 'in_progress', 'completed')",
    )


def downgrade() -> None:
    op.drop_constraint("chk_tasks_status", "tasks", type_="check")
    op.alter_column(
        "tags",
        "created_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "tasks",
        "created_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "tasks",
        "status",
        existing_type=sa.String(length=20),
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "users",
        "created_at",
        existing_type=sa.DateTime(),
        existing_nullable=False,
        server_default=None,
    )

