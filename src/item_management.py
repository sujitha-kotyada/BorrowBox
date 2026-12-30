"""Module 1 – Item Management (Student 1: Kotyada Sujitha).

GitHub Issue: #1

This module implements item listing management using the shared SQLite
database helper from ``src.database`` (``get_connection``).

See ``docs/database_design.md`` for the complete interface contract and rules.
"""

import sqlite3

from src.database import get_connection


def _validate_required_text(value, field_name):
    """Validate and trim a required text field."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a non-empty string.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned


def _clean_optional_text(value, field_name):
    """Validate and trim an optional text field."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string or None.")
    cleaned = value.strip()
    return cleaned if cleaned else None


def add_item(name, description, category, owner):
    """Add a new lendable item to the shared ``items`` table.

    Parameters:
        name (str): Name of the item (required, non-empty).
        description (str | None): Optional description of the item.
        category (str): Category label (required, non-empty).
        owner (str): Name or identifier of the item owner (required, non-empty).

    Returns:
        int: ID of the newly created item record.

    Raises:
        ValueError: If ``name``, ``category``, or ``owner`` is empty or invalid,
            or if ``description`` is neither a string nor ``None``.
        RuntimeError: If a database error occurs while inserting the item.

    Business Rules:
        - Newly added items default to availability ``'available'``.
        - Required fields (``name``, ``category``, ``owner``) must be non-empty.
        - Leading and trailing whitespace is trimmed before saving.
    """
    clean_name = _validate_required_text(name, "Item name")
    clean_description = _clean_optional_text(description, "Description")
    clean_category = _validate_required_text(category, "Category")
    clean_owner = _validate_required_text(owner, "Owner")

    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO items (name, description, category, owner, availability)
                VALUES (?, ?, ?, ?, 'available')
                """,
                (clean_name, clean_description, clean_category, clean_owner),
            )
            return int(cursor.lastrowid)
    except sqlite3.Error as exc:
        raise RuntimeError(f"Database error while adding item: {exc}") from exc
    finally:
        conn.close()


def get_all_items():
    """Retrieve all listed items from the shared ``items`` table.

    Returns:
        list[dict]: All item records ordered by ``id`` ascending. Each
        dictionary contains ``id``, ``name``, ``description``, ``category``,
        ``owner``, and ``availability``. Returns an empty list if no items exist.

    Raises:
        RuntimeError: If a database error occurs while fetching items.
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, name, description, category, owner, availability
            FROM items
            ORDER BY id ASC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as exc:
        raise RuntimeError(f"Database error while retrieving items: {exc}") from exc
    finally:
        conn.close()


def _validate_item_id(item_id):
    """Validate that an item ID is a positive integer (excluding booleans)."""
    if isinstance(item_id, bool) or not isinstance(item_id, int) or item_id <= 0:
        raise ValueError("Item ID must be a positive integer.")
    return item_id


def search_items(keyword):
    """Search listed items matching a keyword.

    Matches case-insensitively against item ``name``, ``description``, and
    ``category`` using partial matching.

    Parameters:
        keyword (str): Non-empty search term.

    Returns:
        list[dict]: Matching item records ordered by ``id`` ascending. Each
        dictionary contains ``id``, ``name``, ``description``, ``category``,
        ``owner``, and ``availability``. Returns an empty list if no items match.

    Raises:
        ValueError: If ``keyword`` is empty or not a string.
        RuntimeError: If a database error occurs while searching items.
    """
    clean_keyword = _validate_required_text(keyword, "Search keyword")
    escaped = (
        clean_keyword.lower()
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    pattern = f"%{escaped}%"

    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, name, description, category, owner, availability
            FROM items
            WHERE LOWER(name) LIKE ? ESCAPE '\\'
               OR LOWER(COALESCE(description, '')) LIKE ? ESCAPE '\\'
               OR LOWER(category) LIKE ? ESCAPE '\\'
            ORDER BY id ASC
            """,
            (pattern, pattern, pattern),
        ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as exc:
        raise RuntimeError(f"Database error while searching items: {exc}") from exc
    finally:
        conn.close()


def filter_items_by_category(category):
    """Retrieve all items belonging to a specific category.

    Category matching is case-insensitive.

    Parameters:
        category (str): Non-empty category name to filter by.

    Returns:
        list[dict]: Matching item records ordered by ``id`` ascending. Returns
        an empty list if no items belong to the category.

    Raises:
        ValueError: If ``category`` is empty or not a string.
        RuntimeError: If a database error occurs while filtering items.
    """
    clean_category = _validate_required_text(category, "Category")

    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, name, description, category, owner, availability
            FROM items
            WHERE LOWER(category) = ?
            ORDER BY id ASC
            """,
            (clean_category.lower(),),
        ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as exc:
        raise RuntimeError(f"Database error while filtering items: {exc}") from exc
    finally:
        conn.close()


def update_item(item_id, name, description, category):
    """Update editable details of an existing item.

    Parameters:
        item_id (int): Positive ID of the item to update.
        name (str): Updated item name (required, non-empty).
        description (str | None): Updated description.
        category (str): Updated category (required, non-empty).

    Returns:
        bool: ``True`` if the item was found and updated.

    Raises:
        ValueError: If ``item_id``, ``name``, ``category``, or ``description``
            is invalid.
        LookupError: If no item with ``item_id`` exists.
        RuntimeError: If a database error occurs while updating the item.

    Business Rules:
        - Does not modify ``owner`` or ``availability``.
        - Required fields (``name``, ``category``) must be non-empty.
    """
    valid_id = _validate_item_id(item_id)
    clean_name = _validate_required_text(name, "Item name")
    clean_description = _clean_optional_text(description, "Description")
    clean_category = _validate_required_text(category, "Category")

    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                UPDATE items
                SET name = ?, description = ?, category = ?
                WHERE id = ?
                """,
                (clean_name, clean_description, clean_category, valid_id),
            )
            if cursor.rowcount == 0:
                raise LookupError(f"Item with ID {valid_id} does not exist.")
            return True
    except sqlite3.Error as exc:
        raise RuntimeError(f"Database error while updating item: {exc}") from exc
    finally:
        conn.close()


def delete_item(item_id):
    """Delete an item listing from the shared ``items`` table.

    Parameters:
        item_id (int): Positive ID of the item to delete.

    Returns:
        bool: ``True`` if the item was found and deleted.

    Raises:
        ValueError: If ``item_id`` is invalid, if the item is currently
            ``'borrowed'``, or if borrowing records reference the item.
        LookupError: If no item with ``item_id`` exists.
        RuntimeError: If a database error occurs while deleting the item.
    """
    valid_id = _validate_item_id(item_id)

    conn = get_connection()
    try:
        with conn:
            row = conn.execute(
                "SELECT id, availability FROM items WHERE id = ?",
                (valid_id,),
            ).fetchone()
            if row is None:
                raise LookupError(f"Item with ID {valid_id} does not exist.")
            if row["availability"] == "borrowed":
                raise ValueError(
                    f"Cannot delete item with ID {valid_id} while it is borrowed."
                )

            cursor = conn.execute("DELETE FROM items WHERE id = ?", (valid_id,))
            if cursor.rowcount == 0:
                raise LookupError(f"Item with ID {valid_id} does not exist.")
            return True
    except sqlite3.IntegrityError as exc:
        raise ValueError(
            f"Cannot delete item with ID {valid_id} because it is referenced by existing requests."
        ) from exc
    except sqlite3.Error as exc:
        raise RuntimeError(f"Database error while deleting item: {exc}") from exc
    finally:
        conn.close()
