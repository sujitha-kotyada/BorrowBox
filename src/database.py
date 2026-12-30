"""Shared SQLite database foundation for BorrowBox.

Both Module 1 (item_management.py) and Module 2 (borrowing_management.py)
must reuse ``get_connection`` from this module so that all operations share
a single SQLite database with foreign-key enforcement enabled.
"""

from pathlib import Path
import sqlite3

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "borrowbox.db"

ALLOWED_AVAILABILITY = ("available", "borrowed")
ALLOWED_REQUEST_STATUSES = ("pending", "approved", "rejected", "returned")


def get_connection(db_path=None):
    """Open and return a SQLite connection to the shared BorrowBox database.

    Parameters:
        db_path (str | Path | None): Optional path to the SQLite database file.
            Pass ``":memory:"`` for an in-memory database or a temporary file
            path during testing. Defaults to ``DEFAULT_DB_PATH``.

    Returns:
        sqlite3.Connection: Connection configured with ``sqlite3.Row`` row
        factory and ``PRAGMA foreign_keys = ON``.
    """
    target_path = DEFAULT_DB_PATH if db_path is None else db_path

    if str(target_path) != ":memory:":
        path_obj = Path(target_path)
        path_obj.parent.mkdir(parents=True, exist_ok=True)
        target_path = str(path_obj)

    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path=None):
    """Create the shared BorrowBox database tables if they do not exist.

    Safe to call multiple times: existing tables and records are preserved.

    Parameters:
        db_path (str | Path | None): Optional path to the SQLite database file.
            Defaults to ``DEFAULT_DB_PATH``.

    Returns:
        Path | str: The database path that was initialized.
    """
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    category TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    availability TEXT NOT NULL DEFAULT 'available'
                        CHECK (availability IN ('available', 'borrowed'))
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS borrowing_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    borrower TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'approved', 'rejected', 'returned')),
                    FOREIGN KEY (item_id) REFERENCES items(id)
                )
                """
            )
    finally:
        conn.close()

    return DEFAULT_DB_PATH if db_path is None else db_path


if __name__ == "__main__":
    initialized_path = init_db()
    print(f"BorrowBox database initialized at: {initialized_path}")
