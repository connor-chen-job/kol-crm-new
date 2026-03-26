"""initial schema

Revision ID: 0001
Revises: -
Create Date: 2026-03-19
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- Create enums ---
    user_role = postgresql.ENUM(
        "admin",
        "regional_manager",
        "bd_fulltime",
        "bd_parttime",
        name="user_role",
        create_type=False,
    )
    kol_source = postgresql.ENUM(
        "manual",
        "crawler",
        "import",
        name="kol_source",
        create_type=False,
    )
    platform_type = postgresql.ENUM(
        "twitter",
        "instagram",
        "telegram",
        "youtube",
        "tiktok",
        name="platform_type",
        create_type=False,
    )
    campaign_status = postgresql.ENUM(
        "draft",
        "active",
        "completed",
        "archived",
        name="campaign_status",
        create_type=False,
    )
    collaboration_status = postgresql.ENUM(
        "identified",
        "contacted",
        "negotiating",
        "agreed",
        "content_review",
        "published",
        "paid",
        "cancelled",
        name="collaboration_status",
        create_type=False,
    )
    crawl_job_status = postgresql.ENUM(
        "pending",
        "running",
        "completed",
        "failed",
        name="crawl_job_status",
        create_type=False,
    )

    user_role.create(op.get_bind(), checkfirst=True)
    kol_source.create(op.get_bind(), checkfirst=True)
    platform_type.create(op.get_bind(), checkfirst=True)
    campaign_status.create(op.get_bind(), checkfirst=True)
    collaboration_status.create(op.get_bind(), checkfirst=True)
    crawl_job_status.create(op.get_bind(), checkfirst=True)

    # --- 1. regions ---
    op.create_table(
        "regions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_regions_code", "regions", ["code"], unique=True)

    # --- 2. users ---
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("hashed_password", sa.String(1024), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("regions.id"), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # --- 3. kols ---
    op.create_table(
        "kols",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("contact_person", sa.String(255), nullable=True),
        sa.Column("contact_info", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("regions.id"), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("source", kol_source, nullable=False, server_default="manual"),
        sa.Column("tags", postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column("pricing", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )

    # --- 4. kol_platforms ---
    op.create_table(
        "kol_platforms",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "kol_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("kols.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("platform", platform_type, nullable=False),
        sa.Column("handle", sa.String(255), nullable=True),
        sa.Column("url", sa.String(2048), nullable=True),
        sa.Column("followers", sa.Integer(), nullable=True),
        sa.Column("engagement_rate", sa.Float(), nullable=True),
        sa.Column("last_scraped_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )

    # --- 5. campaigns ---
    op.create_table(
        "campaigns",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("budget", sa.Numeric(12, 2), nullable=True),
        sa.Column("status", campaign_status, nullable=False, server_default="draft"),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )

    # --- 6. collaborations ---
    op.create_table(
        "collaborations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "campaign_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("campaigns.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "kol_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("kols.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("assigned_bd", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", collaboration_status, nullable=False, server_default="identified"),
        sa.Column("agreed_price", sa.Numeric(10, 2), nullable=True),
        sa.Column("contract_notes", sa.Text(), nullable=True),
        sa.Column("publish_deadline", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )

    # --- 7. campaign_links ---
    op.create_table(
        "campaign_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "collaboration_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("collaborations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("platform", platform_type, nullable=False),
        sa.Column("url", sa.String(2048), nullable=False),
        sa.Column("published_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )

    # --- 8. link_metrics ---
    op.create_table(
        "link_metrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "campaign_link_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("campaign_links.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("recorded_at", sa.DateTime(), nullable=False),
        sa.Column("views", sa.Integer(), nullable=True),
        sa.Column("likes", sa.Integer(), nullable=True),
        sa.Column("comments", sa.Integer(), nullable=True),
        sa.Column("shares", sa.Integer(), nullable=True),
        sa.Column("engagement_rate", sa.Float(), nullable=True),
    )

    # --- 9. affiliates ---
    op.create_table(
        "affiliates",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("regions.id"), nullable=True),
        sa.Column("contact_info", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )

    # --- 10. crawl_jobs ---
    op.create_table(
        "crawl_jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("platform", platform_type, nullable=False),
        sa.Column("query_params", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("status", crawl_job_status, nullable=False, server_default="pending"),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.Column("results_count", sa.Integer(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table("crawl_jobs")
    op.drop_table("affiliates")
    op.drop_table("link_metrics")
    op.drop_table("campaign_links")
    op.drop_table("collaborations")
    op.drop_table("campaigns")
    op.drop_table("kol_platforms")
    op.drop_table("kols")
    op.drop_table("users")
    op.drop_table("regions")

    # Drop enums
    op.execute("DROP TYPE IF EXISTS crawl_job_status")
    op.execute("DROP TYPE IF EXISTS collaboration_status")
    op.execute("DROP TYPE IF EXISTS campaign_status")
    op.execute("DROP TYPE IF EXISTS platform_type")
    op.execute("DROP TYPE IF EXISTS kol_source")
    op.execute("DROP TYPE IF EXISTS user_role")
