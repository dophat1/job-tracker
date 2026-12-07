"""Copy existing local applications into the configured PostgreSQL database.

Run once with DATABASE_URL set. Re-running skips rows whose IDs already exist.
"""

import os
import sqlite3

from sqlalchemy import text

from db.database import DB_PATH, get_engine, init_db


COLUMNS = (
    "id", "company", "role", "date_applied", "status", "work_form", "source",
    "location", "salary_range", "last_update", "response_date", "notes",
)


def migrate() -> int:
    if not os.environ.get("DATABASE_URL", "").strip():
        raise SystemExit("Set DATABASE_URL to your hosted PostgreSQL URL first.")
    if not DB_PATH.is_file():
        raise SystemExit(f"Local SQLite database not found: {DB_PATH}")

    engine = get_engine()
    if engine.dialect.name != "postgresql":
        raise SystemExit("DATABASE_URL must point to PostgreSQL.")
    init_db()

    with sqlite3.connect(DB_PATH) as sqlite_conn:
        sqlite_conn.row_factory = sqlite3.Row
        rows = [dict(row) for row in sqlite_conn.execute(
            f"SELECT {', '.join(COLUMNS)} FROM applications ORDER BY id"
        )]

    names = ", ".join(COLUMNS)
    params = ", ".join(f":{name}" for name in COLUMNS)
    with engine.begin() as conn:
        count = 0
        for row in rows:
            result = conn.execute(text(
                f"INSERT INTO applications ({names}) VALUES ({params}) "
                "ON CONFLICT (id) DO NOTHING"
            ), row)
            count += result.rowcount
        if rows:
            conn.execute(text("""
                SELECT setval(
                    pg_get_serial_sequence('applications', 'id'),
                    (SELECT MAX(id) FROM applications)
                )
            """))
    return count


if __name__ == "__main__":
    print(f"Imported {migrate()} application(s).")
