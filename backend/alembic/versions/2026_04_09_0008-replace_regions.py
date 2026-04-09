"""replace region list with the new 18 regions

Revision ID: 0008
Revises: 0007
Create Date: 2026-04-09
"""

import uuid

from sqlalchemy import text

from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


# New canonical region list (code -> name)
NEW_REGIONS = [
    ("CN", "China"),
    ("OC", "Oceania"),
    ("JP", "Japan"),
    ("SA", "South Asia"),
    ("IDN", "Indonesia"),
    ("VN", "Vietnam"),
    ("CIS", "CIS"),
    ("TR", "Turkey"),
    ("PK", "Pakistan"),
    ("AF", "Africa"),
    ("ZA", "South Africa"),
    ("FR", "France"),
    ("DE", "Germany"),
    ("EU", "Europe"),
    ("US", "United States"),
    ("AR", "Argentina"),
    ("BR", "Brazil"),
    ("Other", "Other"),
]


def upgrade() -> None:
    conn = op.get_bind()

    # Insert new regions if not already present (idempotent by code)
    for code, name in NEW_REGIONS:
        existing = conn.execute(
            text("SELECT id FROM regions WHERE code = :code"),
            {"code": code},
        ).fetchone()
        if existing is None:
            conn.execute(
                text(
                    "INSERT INTO regions (id, code, name, created_at, updated_at) "
                    "VALUES (:id, :code, :name, NOW(), NOW())"
                ),
                {"id": str(uuid.uuid4()), "code": code, "name": name},
            )

    # Delete obsolete regions that are NOT referenced by any user/KOL/affiliate
    valid_codes = [c for c, _ in NEW_REGIONS]
    placeholders = ", ".join(f":c{i}" for i in range(len(valid_codes)))
    params = {f"c{i}": c for i, c in enumerate(valid_codes)}
    sql = f"DELETE FROM regions WHERE code NOT IN ({placeholders}) AND id NOT IN (SELECT region_id FROM users WHERE region_id IS NOT NULL) AND id NOT IN (SELECT region_id FROM kols WHERE region_id IS NOT NULL) AND id NOT IN (SELECT region_id FROM affiliates WHERE region_id IS NOT NULL)"  # noqa: S608, E501
    conn.execute(text(sql), params)


def downgrade() -> None:
    # Not reversible — would lose new region UUIDs
    pass
