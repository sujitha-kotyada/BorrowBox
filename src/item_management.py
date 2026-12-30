"""Module 1 – Item Management (Student 1: Kotyada Sujitha).

GitHub Issue: #1

This file defines the agreed interface contract for the Item Management module.
Implement these functions on a separate Git feature branch using the shared
database helper from ``src.database`` (``get_connection``).

See ``docs/database_design.md`` for the complete interface contract and rules.
"""

# Example import to use when implementing this module:
# from src.database import get_connection


def add_item(name, description, category, owner):
    """Add a new lendable item to the shared ``items`` table.

    Parameters:
        name (str): Name of the item (required, non-empty).
        description (str | None): Optional description of the item.
        category (str): Category label (required, non-empty).
        owner (str): Name or identifier of the item owner (required, non-empty).

    Returns:
        int | dict: Created item ID or created item record (finalize consistently
        with Module 2 and document in ``docs/database_design.md``).

    Business Rules:
        - Newly added items default to availability ``'available'``.
        - Required fields (``name``, ``category``, ``owner``) must be non-empty.
    """
    raise NotImplementedError("TODO (Student 1 / Issue #1): Implement add_item().")


def get_all_items():
    """Retrieve all listed items from the shared ``items`` table.

    Returns:
        list[dict] | list[sqlite3.Row]: All item records ordered consistently
        (for example, by ``id`` ascending).
    """
    raise NotImplementedError("TODO (Student 1 / Issue #1): Implement get_all_items().")


def search_items(keyword):
    """Search listed items matching a keyword.

    Parameters:
        keyword (str): Case-insensitive search term matched against item name
            (and optionally description or category).

    Returns:
        list[dict] | list[sqlite3.Row]: Matching item records.

    Business Rules:
        - Should use parameterized SQL queries to prevent SQL injection.
    """
    raise NotImplementedError("TODO (Student 1 / Issue #1): Implement search_items().")


def update_item(item_id, name, description, category):
    """Update editable details of an existing item.

    Parameters:
        item_id (int): ID of the item to update.
        name (str): Updated item name (required, non-empty).
        description (str | None): Updated description.
        category (str): Updated category (required, non-empty).

    Returns:
        bool: True if the item was found and updated, False otherwise.

    Business Rules:
        - Does not overwrite ``owner`` or ``availability``.
        - Required fields (``name``, ``category``) must be non-empty.
    """
    raise NotImplementedError("TODO (Student 1 / Issue #1): Implement update_item().")


def delete_item(item_id):
    """Delete an item listing from the shared ``items`` table.

    Parameters:
        item_id (int): ID of the item to delete.

    Returns:
        bool: True if the item was found and deleted, False otherwise.

    Business Rules:
        - Do not delete an item that is currently ``'borrowed'``.
        - Respect foreign-key references in ``borrowing_requests``.
    """
    raise NotImplementedError("TODO (Student 1 / Issue #1): Implement delete_item().")
