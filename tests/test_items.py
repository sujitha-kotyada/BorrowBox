"""Unit tests for Module 1 – Item Management (Student 1 / Issue #1)."""

import pytest

from src import database, item_management


EXPECTED_FUNCTIONS = (
    "add_item",
    "get_all_items",
    "search_items",
    "filter_items_by_category",
    "update_item",
    "delete_item",
)


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Initialize an isolated temporary SQLite database for each test."""
    db_path = tmp_path / "test_borrowbox.db"
    database.init_db(db_path)
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_path)
    return db_path


def test_item_management_interface_defined():
    """Verify the agreed Module 1 interface functions are defined."""
    for func_name in EXPECTED_FUNCTIONS:
        assert callable(getattr(item_management, func_name))


def test_add_item_success(temp_db):
    """Verify adding a valid item trims fields, defaults availability, and returns an int ID."""
    item_id = item_management.add_item(
        "  Scientific Calculator  ",
        "  Casio fx-991EX  ",
        "  Electronics  ",
        "  Sujitha  ",
    )

    assert isinstance(item_id, int)
    assert item_id > 0

    items = item_management.get_all_items()
    assert len(items) == 1
    assert items[0] == {
        "id": item_id,
        "name": "Scientific Calculator",
        "description": "Casio fx-991EX",
        "category": "Electronics",
        "owner": "Sujitha",
        "availability": "available",
    }


@pytest.mark.parametrize("invalid_name", ["", "   ", None])
def test_add_item_rejects_empty_name(temp_db, invalid_name):
    """Verify an empty or invalid item name is rejected and not inserted."""
    with pytest.raises(ValueError):
        item_management.add_item(invalid_name, "Good condition", "Books", "Sujitha")

    assert item_management.get_all_items() == []


@pytest.mark.parametrize("invalid_category", ["", "   ", None])
def test_add_item_rejects_empty_category(temp_db, invalid_category):
    """Verify an empty or invalid category is rejected and not inserted."""
    with pytest.raises(ValueError):
        item_management.add_item("Umbrella", "Large black umbrella", invalid_category, "Sujitha")

    assert item_management.get_all_items() == []


@pytest.mark.parametrize("invalid_owner", ["", "   ", None])
def test_add_item_rejects_empty_owner(temp_db, invalid_owner):
    """Verify an empty or invalid owner is rejected and not inserted."""
    with pytest.raises(ValueError):
        item_management.add_item("Projector", "Mini HD projector", "Electronics", invalid_owner)

    assert item_management.get_all_items() == []


def test_get_all_items_returns_registered_items(temp_db):
    """Verify all registered items are returned as dicts with expected keys."""
    first_id = item_management.add_item("DSA Book", "Third edition", "Books", "Sujitha")
    second_id = item_management.add_item("Badminton Racket", None, "Sports", "Rupa")

    items = item_management.get_all_items()

    assert len(items) == 2
    assert all(isinstance(item, dict) for item in items)
    assert items == [
        {
            "id": first_id,
            "name": "DSA Book",
            "description": "Third edition",
            "category": "Books",
            "owner": "Sujitha",
            "availability": "available",
        },
        {
            "id": second_id,
            "name": "Badminton Racket",
            "description": None,
            "category": "Sports",
            "owner": "Rupa",
            "availability": "available",
        },
    ]


def test_get_all_items_returns_empty_list_when_none_exist(temp_db):
    """Verify an empty list is returned when no items are registered."""
    assert item_management.get_all_items() == []


def test_search_items_by_name(temp_db):
    """Verify searching matches item names."""
    item_management.add_item("Scientific Calculator", "Casio fx-991EX", "Electronics", "Sujitha")
    item_management.add_item("DSA Book", "Algorithms textbook", "Books", "Rupa")

    results = item_management.search_items("Calculator")
    assert len(results) == 1
    assert results[0]["name"] == "Scientific Calculator"


def test_search_items_by_description(temp_db):
    """Verify searching matches item descriptions."""
    item_management.add_item("Scientific Calculator", "Casio fx-991EX", "Electronics", "Sujitha")
    item_management.add_item("DSA Book", "Algorithms textbook", "Books", "Rupa")

    results = item_management.search_items("Algorithms")
    assert len(results) == 1
    assert results[0]["name"] == "DSA Book"


def test_search_items_by_category(temp_db):
    """Verify searching matches item categories."""
    item_management.add_item("Badminton Racket", "Yonex carbon", "Sports", "Rupa")
    item_management.add_item("Umbrella", "Large folding umbrella", "Accessories", "Sujitha")

    results = item_management.search_items("Sports")
    assert len(results) == 1
    assert results[0]["name"] == "Badminton Racket"


def test_search_items_case_insensitive_partial(temp_db):
    """Verify searching is case-insensitive and supports partial matches."""
    item_management.add_item("Scientific Calculator", "Casio fx-991EX", "Electronics", "Sujitha")
    item_management.add_item("Mini Projector", "Portable HD projector", "Electronics", "Rupa")

    results = item_management.search_items("electr")
    assert len(results) == 2
    assert [item["name"] for item in results] == ["Scientific Calculator", "Mini Projector"]

    partial_name = item_management.search_items("CALC")
    assert len(partial_name) == 1
    assert partial_name[0]["name"] == "Scientific Calculator"


def test_search_items_no_results(temp_db):
    """Verify searching returns an empty list when nothing matches."""
    item_management.add_item("DSA Book", "Algorithms textbook", "Books", "Sujitha")

    assert item_management.search_items("skateboard") == []


@pytest.mark.parametrize("invalid_keyword", ["", "   ", None, 123])
def test_search_items_invalid_keyword(temp_db, invalid_keyword):
    """Verify invalid or empty search keywords raise ValueError."""
    with pytest.raises(ValueError):
        item_management.search_items(invalid_keyword)


def test_update_item_success(temp_db):
    """Verify updating an existing item returns True and saves trimmed values."""
    item_id = item_management.add_item("Old Name", "Old description", "Books", "Sujitha")

    updated = item_management.update_item(
        item_id,
        "  New Name  ",
        "  Updated description  ",
        "  Reference  ",
    )

    assert updated is True
    items = item_management.get_all_items()
    assert len(items) == 1
    assert items[0] == {
        "id": item_id,
        "name": "New Name",
        "description": "Updated description",
        "category": "Reference",
        "owner": "Sujitha",
        "availability": "available",
    }


def test_update_item_preserves_owner_and_availability(temp_db):
    """Verify update_item never changes owner or availability."""
    item_id = item_management.add_item("Projector", "HD projector", "Electronics", "Sujitha")

    conn = database.get_connection(temp_db)
    try:
        with conn:
            conn.execute(
                "UPDATE items SET availability = 'borrowed' WHERE id = ?",
                (item_id,),
            )
    finally:
        conn.close()

    assert item_management.update_item(item_id, "HD Projector", "4K ready", "AV Gear") is True
    item = item_management.get_all_items()[0]
    assert item["owner"] == "Sujitha"
    assert item["availability"] == "borrowed"
    assert item["name"] == "HD Projector"
    assert item["description"] == "4K ready"
    assert item["category"] == "AV Gear"


def test_update_nonexistent_item_raises_lookup_error(temp_db):
    """Verify updating a missing item raises LookupError."""
    with pytest.raises(LookupError):
        item_management.update_item(999, "Ghost Item", "Missing", "Misc")


@pytest.mark.parametrize("invalid_id", [0, -1, "1", True, None])
def test_update_item_invalid_id(temp_db, invalid_id):
    """Verify invalid item IDs are rejected by update_item."""
    with pytest.raises(ValueError):
        item_management.update_item(invalid_id, "Name", "Desc", "Cat")


@pytest.mark.parametrize(
    ("name", "category"),
    [("", "Books"), ("   ", "Books"), ("Book", ""), ("Book", "   "), (None, "Books")],
)
def test_update_item_invalid_fields(temp_db, name, category):
    """Verify empty or invalid required fields are rejected by update_item."""
    item_id = item_management.add_item("Book", "Desc", "Books", "Sujitha")
    with pytest.raises(ValueError):
        item_management.update_item(item_id, name, "Desc", category)


def test_delete_item_success(temp_db):
    """Verify deleting an existing available item returns True and removes it."""
    item_id = item_management.add_item("Umbrella", "Folding umbrella", "Accessories", "Sujitha")

    assert item_management.delete_item(item_id) is True
    assert item_management.get_all_items() == []


def test_delete_nonexistent_item_raises_lookup_error(temp_db):
    """Verify deleting a missing item raises LookupError."""
    with pytest.raises(LookupError):
        item_management.delete_item(999)


@pytest.mark.parametrize("invalid_id", [0, -5, "abc", False, None])
def test_delete_item_invalid_id(temp_db, invalid_id):
    """Verify invalid item IDs are rejected by delete_item."""
    with pytest.raises(ValueError):
        item_management.delete_item(invalid_id)


def test_delete_borrowed_item_rejected(temp_db):
    """Verify borrowed items cannot be deleted."""
    item_id = item_management.add_item("Laptop", "Dell XPS", "Electronics", "Sujitha")

    conn = database.get_connection(temp_db)
    try:
        with conn:
            conn.execute(
                "UPDATE items SET availability = 'borrowed' WHERE id = ?",
                (item_id,),
            )
    finally:
        conn.close()

    with pytest.raises(ValueError):
        item_management.delete_item(item_id)

    assert len(item_management.get_all_items()) == 1


def test_filter_items_by_category(temp_db):
    """Verify filtering returns only items in the requested category."""
    item_management.add_item("DSA Book", "Edition 3", "Books", "Sujitha")
    item_management.add_item("Calculator", "Casio", "Electronics", "Rupa")
    item_management.add_item("Python Guide", "Beginner book", "Books", "Rupa")

    books = item_management.filter_items_by_category("Books")
    assert [item["name"] for item in books] == ["DSA Book", "Python Guide"]


def test_filter_items_by_category_case_insensitive(temp_db):
    """Verify category filtering is case-insensitive and trims whitespace."""
    item_management.add_item("Calculator", "Casio", "Electronics", "Sujitha")
    item_management.add_item("Umbrella", "Black", "Accessories", "Rupa")

    results = item_management.filter_items_by_category("  eLeCtRoNiCs  ")
    assert len(results) == 1
    assert results[0]["name"] == "Calculator"


def test_filter_items_by_category_no_matches(temp_db):
    """Verify filtering returns an empty list when no items match."""
    item_management.add_item("DSA Book", "Edition 3", "Books", "Sujitha")

    assert item_management.filter_items_by_category("Sports") == []


@pytest.mark.parametrize("invalid_category", ["", "   ", None, 42])
def test_filter_items_by_category_invalid_input(temp_db, invalid_category):
    """Verify invalid or empty categories raise ValueError."""
    with pytest.raises(ValueError):
        item_management.filter_items_by_category(invalid_category)
