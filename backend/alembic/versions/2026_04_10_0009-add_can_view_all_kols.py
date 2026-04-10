"""add can_view_all_kols flag to users

Revision ID: 0009
Revises: 0008
Create Date: 2026-04-10
"""

import sqlalchemy as sa

from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("can_view_all_kols", sa.Boolean(), server_default="false", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "can_view_all_kols")
