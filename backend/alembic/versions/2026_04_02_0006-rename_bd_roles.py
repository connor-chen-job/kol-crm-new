"""rename bd_fulltime/bd_parttime to payfi_bd/trading_bd

Revision ID: 0006
Revises: 0005
Create Date: 2026-04-02
"""

import contextlib

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with contextlib.suppress(Exception):
        op.execute("ALTER TYPE user_role RENAME VALUE 'bd_fulltime' TO 'payfi_bd'")
    with contextlib.suppress(Exception):
        op.execute("ALTER TYPE user_role RENAME VALUE 'bd_parttime' TO 'trading_bd'")


def downgrade() -> None:
    with contextlib.suppress(Exception):
        op.execute("ALTER TYPE user_role RENAME VALUE 'payfi_bd' TO 'bd_fulltime'")
    with contextlib.suppress(Exception):
        op.execute("ALTER TYPE user_role RENAME VALUE 'trading_bd' TO 'bd_parttime'")
