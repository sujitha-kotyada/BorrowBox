"""Initial tests for Module 1 – Item Management (Student 1 / Issue #1).

Module functionality is not implemented yet. Keep placeholder tests skipped
until Student 1 implements ``src/item_management.py``.
"""

import pytest

from src import item_management


EXPECTED_FUNCTIONS = (
    "add_item",
    "get_all_items",
    "search_items",
    "update_item",
    "delete_item",
)


def test_item_management_interface_defined():
    """Verify the agreed Module 1 interface functions are defined."""
    for func_name in EXPECTED_FUNCTIONS:
        assert callable(getattr(item_management, func_name))


@pytest.mark.skip(reason="Pending Module 1 implementation (Student 1 / Issue #1)")
def test_add_and_get_items():
    """TODO: Test adding an item and retrieving listed items."""


@pytest.mark.skip(reason="Pending Module 1 implementation (Student 1 / Issue #1)")
def test_search_items():
    """TODO: Test searching items by keyword."""


@pytest.mark.skip(reason="Pending Module 1 implementation (Student 1 / Issue #1)")
def test_update_and_delete_item():
    """TODO: Test updating and deleting an item listing."""
