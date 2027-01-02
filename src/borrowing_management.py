"""Borrowing request operations for the shared BorrowBox SQLite database."""

import sqlite3

try:
    from src.database import get_connection
except ImportError:  # Support running this module from inside ``src``.
    from database import get_connection


def _required_text(value, field):
    """Return stripped required text or raise a useful validation error."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string.")
    return value.strip()


def _positive_id(value, field):
    """Validate a positive integer identifier, rejecting booleans as IDs."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field} must be a positive integer.")
    return value


def create_request(item_id, borrower):
    """Create a pending request for an available item and return its ID.

    Raises ``ValueError`` when the item is missing/unavailable, the borrower
    is the owner, or that borrower already has an active request for the item.
    """
    item_id = _positive_id(item_id, "item_id")
    borrower = _required_text(borrower, "borrower")
    conn = get_connection()
    try:
        with conn:
            # Serialize the availability and duplicate checks with the insert.
            conn.execute("BEGIN IMMEDIATE")
            item = conn.execute(
                "SELECT owner, availability FROM items WHERE id = ?", (item_id,)
            ).fetchone()
            if item is None:
                raise ValueError("The requested item does not exist.")
            if item["availability"] != "available":
                raise ValueError("The requested item is not available.")
            if borrower.casefold() == item["owner"].strip().casefold():
                raise ValueError("An owner cannot request their own item.")
            duplicate = conn.execute(
                """SELECT 1 FROM borrowing_requests
                   WHERE item_id = ? AND lower(borrower) = lower(?)
                     AND status IN ('pending', 'approved') LIMIT 1""",
                (item_id, borrower),
            ).fetchone()
            if duplicate:
                raise ValueError("You already have an active request for this item.")
            cursor = conn.execute(
                """INSERT INTO borrowing_requests (item_id, borrower, owner)
                   VALUES (?, ?, ?)""",
                (item_id, borrower, item["owner"]),
            )
            return cursor.lastrowid
    finally:
        conn.close()


def get_requests_for_owner(owner):
    """Return an owner's requests in creation order as dictionaries."""
    owner = _required_text(owner, "owner")
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT br.id, br.item_id, i.name AS item_name, br.borrower,
                      br.owner, br.status
               FROM borrowing_requests AS br
               JOIN items AS i ON i.id = br.item_id
               WHERE LOWER(br.owner) = LOWER(?) ORDER BY br.id ASC""",
            (owner,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def approve_request(request_id, owner):
    """Approve an owner's pending request and atomically mark its item borrowed."""
    request_id = _positive_id(request_id, "request_id")
    owner = _required_text(owner, "owner")
    conn = get_connection()
    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            request = conn.execute(
                """SELECT item_id FROM borrowing_requests
                   WHERE id = ? AND LOWER(owner) = LOWER(?)
                     AND status = 'pending'""",
                (request_id, owner),
            ).fetchone()
            if request is None:
                return False
            item_update = conn.execute(
                "UPDATE items SET availability = 'borrowed' "
                "WHERE id = ? AND availability = 'available'",
                (request["item_id"],),
            )
            if item_update.rowcount != 1:
                return False
            request_update = conn.execute(
                """UPDATE borrowing_requests SET status = 'approved'
                   WHERE id = ? AND LOWER(owner) = LOWER(?)
                     AND status = 'pending'""",
                (request_id, owner),
            )
            return request_update.rowcount == 1
    except sqlite3.Error:
        # The connection context rolls the whole transaction back on failure.
        raise
    finally:
        conn.close()


def reject_request(request_id, owner):
    """Reject an owner's pending request without changing item availability."""
    request_id = _positive_id(request_id, "request_id")
    owner = _required_text(owner, "owner")
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """UPDATE borrowing_requests SET status = 'rejected'
                   WHERE id = ? AND LOWER(owner) = LOWER(?)
                     AND status = 'pending'""",
                (request_id, owner),
            )
            return cursor.rowcount == 1
    finally:
        conn.close()


def confirm_return(request_id, owner):
    """Confirm an approved request's return and restore item availability."""
    request_id = _positive_id(request_id, "request_id")
    owner = _required_text(owner, "owner")
    conn = get_connection()
    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            request = conn.execute(
                """SELECT item_id FROM borrowing_requests
                   WHERE id = ? AND LOWER(owner) = LOWER(?)
                     AND status = 'approved'""",
                (request_id, owner),
            ).fetchone()
            if request is None:
                return False
            item_update = conn.execute(
                "UPDATE items SET availability = 'available' "
                "WHERE id = ? AND availability = 'borrowed'",
                (request["item_id"],),
            )
            if item_update.rowcount != 1:
                return False
            request_update = conn.execute(
                """UPDATE borrowing_requests SET status = 'returned'
                   WHERE id = ? AND LOWER(owner) = LOWER(?)
                     AND status = 'approved'""",
                (request_id, owner),
            )
            return request_update.rowcount == 1
    finally:
        conn.close()


def get_borrowing_history(user):
    """Return requests where ``user`` is borrower or owner, oldest first."""
    user = _required_text(user, "user")
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT br.id, br.item_id, i.name AS item_name, br.borrower,
                      br.owner, br.status
               FROM borrowing_requests AS br
               JOIN items AS i ON i.id = br.item_id
               WHERE LOWER(br.borrower) = LOWER(?)
                  OR LOWER(br.owner) = LOWER(?) ORDER BY br.id ASC""",
            (user, user),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
