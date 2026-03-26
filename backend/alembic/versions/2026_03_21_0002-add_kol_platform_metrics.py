"""add kol platform metrics fields

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-21
"""

import sqlalchemy as sa

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("kol_platforms", sa.Column("last_post_time", sa.DateTime(), nullable=True))
    op.add_column("kol_platforms", sa.Column("avg_views_7d", sa.Integer(), nullable=True))
    op.add_column("kol_platforms", sa.Column("avg_likes_7d", sa.Integer(), nullable=True))
    op.add_column("kol_platforms", sa.Column("avg_retweets_7d", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("kol_platforms", "avg_retweets_7d")
    op.drop_column("kol_platforms", "avg_likes_7d")
    op.drop_column("kol_platforms", "avg_views_7d")
    op.drop_column("kol_platforms", "last_post_time")
