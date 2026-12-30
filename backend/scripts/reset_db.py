"""Database reset utility for local development and demo replays.

Usage:
    # Clear all application tables (keeps alembic_version intact)
    python backend/scripts/reset_db.py

    # Clear inbox data while preserving contacts and knowledge base chunks
    python backend/scripts/reset_db.py --keep-contacts
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy import text

# Insert project root so this script works when run from any directory
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.database import engine
import backend.models  # noqa: F401  (ensures Base.metadata is populated)
from backend.models import Base

INBOX_TABLES = (
    "emails",
    "threads",
    "actions",
    "drafts",
    "processing_jobs",
    "audit_log",
)


def reset_database(keep_contacts: bool = False) -> None:
    """Truncate either inbox tables or all ORM tables and restart IDs."""
    if keep_contacts:
        table_names = list(INBOX_TABLES)
        scope = "inbox data (contacts and knowledge base chunks preserved)"
    else:
        table_names = [
            name for name in Base.metadata.tables.keys() if name != "alembic_version"
        ]
        scope = "all application tables"

    if not table_names:
        print("No tables found to reset.")
        return

    print(f"Clearing {scope}: {', '.join(table_names)}...")
    with engine.begin() as conn:
        sql = f"TRUNCATE TABLE {', '.join(table_names)} RESTART IDENTITY CASCADE;"
        conn.execute(text(sql))
    print("Database reset complete.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Reset Agentic CRM database tables.")
    parser.add_argument(
        "--keep-contacts",
        action="store_true",
        help="Clear only inbox tables while preserving contacts and knowledge_chunks.",
    )
    args = parser.parse_args()
    reset_database(keep_contacts=args.keep_contacts)


if __name__ == "__main__":
    main()
