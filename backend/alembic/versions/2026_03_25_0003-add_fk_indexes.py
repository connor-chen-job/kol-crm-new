"""add indexes on foreign keys and frequently filtered columns

Revision ID: 0003
Revises: 0002
Create Date: 2026-03-25
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Foreign key indexes
    op.create_index("ix_kols_region_id", "kols", ["region_id"])
    op.create_index("ix_users_region_id", "users", ["region_id"])
    op.create_index("ix_kol_platforms_kol_id", "kol_platforms", ["kol_id"])
    op.create_index("ix_collaborations_campaign_id", "collaborations", ["campaign_id"])
    op.create_index("ix_collaborations_kol_id", "collaborations", ["kol_id"])
    op.create_index("ix_collaborations_assigned_bd", "collaborations", ["assigned_bd"])
    op.create_index("ix_campaign_links_collaboration_id", "campaign_links", ["collaboration_id"])
    op.create_index("ix_link_metrics_campaign_link_id", "link_metrics", ["campaign_link_id"])
    op.create_index("ix_campaigns_created_by", "campaigns", ["created_by"])

    # Status / filter indexes
    op.create_index("ix_collaborations_status", "collaborations", ["status"])
    op.create_index("ix_campaigns_status", "campaigns", ["status"])


def downgrade() -> None:
    op.drop_index("ix_campaigns_status", table_name="campaigns")
    op.drop_index("ix_collaborations_status", table_name="collaborations")
    op.drop_index("ix_campaigns_created_by", table_name="campaigns")
    op.drop_index("ix_link_metrics_campaign_link_id", table_name="link_metrics")
    op.drop_index("ix_campaign_links_collaboration_id", table_name="campaign_links")
    op.drop_index("ix_collaborations_assigned_bd", table_name="collaborations")
    op.drop_index("ix_collaborations_kol_id", table_name="collaborations")
    op.drop_index("ix_collaborations_campaign_id", table_name="collaborations")
    op.drop_index("ix_kol_platforms_kol_id", table_name="kol_platforms")
    op.drop_index("ix_users_region_id", table_name="users")
    op.drop_index("ix_kols_region_id", table_name="kols")
