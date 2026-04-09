"""make collaborations.campaign_id nullable for KOL-only follow-up

Revision ID: 0007
Revises: 0006
Create Date: 2026-04-09
"""

from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("collaborations", "campaign_id", nullable=True)


def downgrade() -> None:
    op.alter_column("collaborations", "campaign_id", nullable=False)
