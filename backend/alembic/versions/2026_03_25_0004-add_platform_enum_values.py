"""add missing platform_type enum values

Revision ID: 0004
Revises: 0003
Create Date: 2026-03-25
"""

from sqlalchemy import text

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ALTER TYPE ... ADD VALUE cannot run inside a transaction block.
    # We must commit the current transaction first.
    op.execute(text("COMMIT"))
    op.execute(text("ALTER TYPE platform_type ADD VALUE IF NOT EXISTS 'facebook'"))
    op.execute(text("ALTER TYPE platform_type ADD VALUE IF NOT EXISTS 'twitch'"))
    op.execute(text("ALTER TYPE platform_type ADD VALUE IF NOT EXISTS 'bilibili'"))
    op.execute(text("ALTER TYPE platform_type ADD VALUE IF NOT EXISTS 'other'"))


def downgrade() -> None:
    # PostgreSQL does not support removing enum values
    pass
