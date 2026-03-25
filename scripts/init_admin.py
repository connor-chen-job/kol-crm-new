"""Create the initial admin user.

Usage:
    python scripts/init_admin.py

Reads ADMIN_EMAIL, ADMIN_PASSWORD, and ADMIN_FULL_NAME from environment
variables or .env file. If not set, falls back to interactive prompts.
"""

import asyncio
import getpass
import os
import sys
from pathlib import Path

# Ensure the backend package is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import settings  # noqa: E402
from app.database import async_session, engine  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.services.auth_service import get_password_hash  # noqa: E402


async def create_admin() -> None:
    """Create the admin user if one does not already exist."""
    from sqlalchemy import select

    # Resolve credentials from env or interactive prompt
    email = os.getenv("ADMIN_EMAIL") or input("Admin email: ").strip()
    full_name = os.getenv("ADMIN_FULL_NAME") or input("Admin full name: ").strip()
    password = os.getenv("ADMIN_PASSWORD")
    if not password:
        password = getpass.getpass("Admin password: ")
        confirm = getpass.getpass("Confirm password: ")
        if password != confirm:
            print("ERROR: Passwords do not match.")
            sys.exit(1)

    if not email or not password or not full_name:
        print("ERROR: email, password, and full_name are all required.")
        sys.exit(1)

    async with async_session() as session:
        # Check if the user already exists
        existing = await session.execute(
            select(User).where(User.email == email)
        )
        if existing.scalar_one_or_none() is not None:
            print(f"Admin user '{email}' already exists. Skipping.")
            return

        admin = User(
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            role=UserRole.admin,
            is_active=True,
        )
        session.add(admin)
        await session.commit()
        print(f"Admin user created: {email} (role={UserRole.admin.value})")


def _redact_url(url: str) -> str:
    """Redact password from database URL for safe logging."""
    import re
    return re.sub(r"://[^:]+:[^@]+@", "://*****:*****@", url)


async def main() -> None:
    print(f"Database: {_redact_url(settings.DATABASE_URL)}")
    await create_admin()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
