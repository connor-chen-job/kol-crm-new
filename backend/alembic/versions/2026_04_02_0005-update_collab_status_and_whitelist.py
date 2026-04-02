"""update collaboration_status enum and add whitelist fields

Revision ID: 0005
Revises: 0004
Create Date: 2026-04-02
"""

from sqlalchemy import text

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- Step 1: Add new enum values to collaboration_status ---
    # ALTER TYPE ... ADD VALUE cannot run inside a transaction block.
    op.execute(text("COMMIT"))
    op.execute(text("ALTER TYPE collaboration_status ADD VALUE IF NOT EXISTS 'yet_assigned_bd'"))
    op.execute(text("ALTER TYPE collaboration_status ADD VALUE IF NOT EXISTS 'assigned_bd'"))
    op.execute(text("ALTER TYPE collaboration_status ADD VALUE IF NOT EXISTS 'responded'"))
    op.execute(text("ALTER TYPE collaboration_status ADD VALUE IF NOT EXISTS 'confirmed'"))
    op.execute(text("ALTER TYPE collaboration_status ADD VALUE IF NOT EXISTS 'whitelisted'"))
    op.execute(text("ALTER TYPE collaboration_status ADD VALUE IF NOT EXISTS 'rejected'"))

    # --- Step 2: Add whitelist fields to collaborations table ---
    op.add_column("collaborations", sa.Column("referral_code", sa.String(255), nullable=True))
    op.add_column("collaborations", sa.Column("wallet_id", sa.String(255), nullable=True))
    op.add_column("collaborations", sa.Column("rebate_type", ARRAY(sa.String(50)), nullable=True))
    op.add_column("collaborations", sa.Column("meme_rebate_rate", sa.Numeric(8, 4), nullable=True))
    op.add_column("collaborations", sa.Column("futures_rebate_rate", sa.Numeric(8, 4), nullable=True))
    op.add_column("collaborations", sa.Column("card_vip_type", sa.String(100), nullable=True))
    op.add_column("collaborations", sa.Column("whitelisted_date", sa.Date(), nullable=True))

    # --- Step 3: Make assigned_bd nullable (for yet_assigned_bd status) ---
    op.alter_column("collaborations", "assigned_bd", nullable=True)

    # --- Step 4: Migrate old status values to new ones ---
    op.execute(
        text("""
        UPDATE collaborations SET status = 'yet_assigned_bd'
        WHERE status = 'identified'
    """)
    )
    op.execute(
        text("""
        UPDATE collaborations SET status = 'responded'
        WHERE status = 'negotiating'
    """)
    )
    op.execute(
        text("""
        UPDATE collaborations SET status = 'confirmed'
        WHERE status IN ('agreed', 'content_review')
    """)
    )
    op.execute(
        text("""
        UPDATE collaborations SET status = 'whitelisted'
        WHERE status IN ('published', 'paid')
    """)
    )
    op.execute(
        text("""
        UPDATE collaborations SET status = 'rejected'
        WHERE status = 'cancelled'
    """)
    )

    # --- Step 5: Update default ---
    op.alter_column(
        "collaborations",
        "status",
        server_default="yet_assigned_bd",
    )


def downgrade() -> None:
    # Remove whitelist columns
    op.drop_column("collaborations", "whitelisted_date")
    op.drop_column("collaborations", "card_vip_type")
    op.drop_column("collaborations", "futures_rebate_rate")
    op.drop_column("collaborations", "meme_rebate_rate")
    op.drop_column("collaborations", "rebate_type")
    op.drop_column("collaborations", "wallet_id")
    op.drop_column("collaborations", "referral_code")

    # Make assigned_bd non-nullable again
    op.alter_column("collaborations", "assigned_bd", nullable=False)

    # Revert status default
    op.alter_column(
        "collaborations",
        "status",
        server_default="identified",
    )

    # Note: PostgreSQL does not support removing enum values
