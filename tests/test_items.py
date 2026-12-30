"""Unit tests for Module 1 – Item Management (Student 1 / Issue #1)."""

import pytest

from src import app as app_module, database, item_management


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


@pytest.fixture
def client(temp_db):
    """Return a Flask test client backed by the isolated temporary database."""
    flask_app = app_module.create_app(db_path=temp_db)
    flask_app.config["TESTING"] = True
    return flask_app.test_client()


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


# --- Flask Route & UI Tests for Item Management ---


def test_items_page_empty_state(client):
    """Verify /items renders cleanly with an empty state when no items exist."""
    response = client.get("/items")
    assert response.status_code == 200
    assert b"Item Management" in response.data
    assert b"No items have been listed yet" in response.data


def test_add_item_route_success(client):
    """Verify POST /items/add creates an item and shows a success message."""
    response = client.post(
        "/items/add",
        data={
            "name": "Scientific Calculator",
            "description": "Casio fx-991EX",
            "category": "Electronics",
            "owner": "Sujitha",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Item added successfully" in response.data
    assert b"Scientific Calculator" in response.data
    assert b"Available" in response.data


def test_add_item_route_validation_error(client):
    """Verify POST /items/add displays an error flash message on invalid input."""
    response = client.post(
        "/items/add",
        data={
            "name": "   ",
            "description": "Missing name",
            "category": "Books",
            "owner": "Sujitha",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Item name cannot be empty." in response.data
    assert item_management.get_all_items() == []


def test_items_page_search_and_category_filter(client):
    """Verify GET /items supports keyword search, category filter, and combined filtering."""
    item_management.add_item("Scientific Calculator", "Casio", "Electronics", "Sujitha")
    item_management.add_item("Mini Projector", "HD ready", "Electronics", "Rupa")
    item_management.add_item("Python Book", "Casio notes included", "Books", "Rupa")

    def listed_section(resp):
        return resp.data.split(b'id="listed-items-heading"', 1)[1]

    search_resp = client.get("/items?q=projector")
    assert search_resp.status_code == 200
    assert b"Mini Projector" in listed_section(search_resp)
    assert b"Python Book" not in listed_section(search_resp)

    filter_resp = client.get("/items?category=books")
    assert filter_resp.status_code == 200
    assert b"Python Book" in listed_section(filter_resp)
    assert b"Scientific Calculator" not in listed_section(filter_resp)

    combined_resp = client.get("/items?q=casio&category=Electronics")
    assert combined_resp.status_code == 200
    assert b"Scientific Calculator" in listed_section(combined_resp)
    assert b"Python Book" not in listed_section(combined_resp)


def test_edit_item_form_and_route_success(client):
    """Verify GET /items?edit=<id> pre-fills form and POST /items/<id>/edit updates item."""
    item_id = item_management.add_item("Old Book", "Ed 1", "Books", "Sujitha")

    form_resp = client.get(f"/items?edit={item_id}")
    assert form_resp.status_code == 200
    assert f"Edit Item #{item_id}".encode() in form_resp.data
    assert b"Old Book" in form_resp.data

    update_resp = client.post(
        f"/items/{item_id}/edit",
        data={
            "name": "New Book",
            "description": "Ed 2",
            "category": "Textbooks",
        },
        follow_redirects=True,
    )
    assert update_resp.status_code == 200
    assert b"Item updated successfully." in update_resp.data
    assert b"New Book" in update_resp.data
    item = item_management.get_all_items()[0]
    assert item["owner"] == "Sujitha"
    assert item["availability"] == "available"


def test_edit_nonexistent_item_route_shows_error(client):
    """Verify editing a missing item shows an error message."""
    resp = client.post(
        "/items/999/edit",
        data={"name": "Ghost", "description": "", "category": "Misc"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"does not exist" in resp.data

    get_resp = client.get("/items?edit=999")
    assert get_resp.status_code == 200
    assert b"was not found" in get_resp.data


def test_delete_item_route_success_and_confirmation_present(client):
    """Verify delete confirmation exists in UI and POST /items/<id>/delete removes item."""
    item_id = item_management.add_item("Umbrella", "Black folding", "Accessories", "Sujitha")

    page_resp = client.get("/items")
    assert b"confirm(" in page_resp.data

    del_resp = client.post(f"/items/{item_id}/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    assert b"Item deleted successfully." in del_resp.data
    assert item_management.get_all_items() == []


def test_delete_borrowed_item_route_blocked(client, temp_db):
    """Verify borrowed items show Borrowed badge, disabled delete button, and reject deletion."""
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

    page_resp = client.get("/items")
    assert b"Borrowed" in page_resp.data
    assert b"disabled" in page_resp.data

    del_resp = client.post(f"/items/{item_id}/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    assert b"while it is borrowed" in del_resp.data
    assert len(item_management.get_all_items()) == 1


def test_delete_nonexistent_item_route_shows_error(client):
    """Verify deleting a nonexistent item shows an error message."""
    del_resp = client.post("/items/999/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    assert b"does not exist" in del_resp.data


def test_existing_home_and_requests_routes_still_work(client):
    """Verify landing page and Module 2 placeholder routes remain intact."""
    assert client.get("/").status_code == 200
    assert client.get("/requests").status_code == 200
    assert client.get("/static/style.css").status_code == 200


def test_delete_confirmation_prevents_xss_and_handles_apostrophes(client):
    """Verify delete confirmation reads item name from data attribute, not inline JS."""
    item_management.add_item("O'Reilly Python Book", "Edition 5", "Books", "Sujitha")
    item_management.add_item("x'); alert(1); //", "Crafted name", "Misc", "Rupa")

    resp = client.get("/items")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")

    # Confirm JS handler reads safely from dataset and never interpolates item.name.
    assert "confirm('Are you sure you want to delete &quot;' + this.dataset.itemName + '&quot;?');" in html
    assert "alert(1)" not in html.split("onsubmit=")[1].split(">")[0]
    assert 'data-item-name="O&#39;Reilly Python Book"' in html
    assert 'data-item-name="x&#39;); alert(1); //"' in html


def test_secret_key_uses_env_or_secure_random_fallback(temp_db, monkeypatch):
    """Verify SECRET_KEY uses env var when set and generates secure random fallback otherwise."""
    monkeypatch.setenv("SECRET_KEY", "configured-test-secret")
    app_with_env = app_module.create_app(db_path=temp_db)
    assert app_with_env.config["SECRET_KEY"] == "configured-test-secret"

    monkeypatch.delenv("SECRET_KEY", raising=False)
    app_random_1 = app_module.create_app(db_path=temp_db)
    app_random_2 = app_module.create_app(db_path=temp_db)
    assert len(app_random_1.config["SECRET_KEY"]) == 64
    assert app_random_1.config["SECRET_KEY"] != "dev-borrowbox-secret-key"
    assert app_random_1.config["SECRET_KEY"] != app_random_2.config["SECRET_KEY"]

    monkeypatch.setenv("SECRET_KEY", "")
    app_empty_env = app_module.create_app(db_path=temp_db)
    assert len(app_empty_env.config["SECRET_KEY"]) == 64


def test_items_page_handles_database_runtime_error_gracefully(client, monkeypatch):
    """Verify RuntimeError from initial get_all_items() returns 200 with generic error message."""
    def fail_get_all():
        raise RuntimeError("sqlite3 internal detail: disk I/O error")

    monkeypatch.setattr(app_module, "get_all_items", fail_get_all)
    resp = client.get("/items")
    assert resp.status_code == 200
    assert b"Unable to load items right now. Please try again later." in resp.data
    assert b"sqlite3 internal detail" not in resp.data


def test_mutation_routes_hide_internal_runtime_error_details(client, monkeypatch):
    """Verify POST routes flash generic messages instead of exposing RuntimeError details."""
    def fail_add(*args):
        raise RuntimeError("internal db failure")

    monkeypatch.setattr(app_module, "add_item", fail_add)
    resp = client.post(
        "/items/add",
        data={"name": "Book", "description": "", "category": "Books", "owner": "Sujitha"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Unable to add item right now. Please try again later." in resp.data
    assert b"internal db failure" not in resp.data


def test_categories_deduplicated_case_insensitively(client):
    """Verify Books, books, and BOOKS appear once in dropdown while filtering matches all."""
    item_management.add_item("Book A", "First", "Books", "Sujitha")
    item_management.add_item("Book B", "Second", "books", "Rupa")
    item_management.add_item("Book C", "Third", "BOOKS", "Sujitha")
    item_management.add_item("Calculator", "Casio", "Electronics", "Sujitha")

    resp = client.get("/items")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    select_html = html.split('id="filter-category"', 1)[1].split("</select>", 1)[0]
    assert select_html.lower().count("<option") == 3  # All Categories, Books, Electronics
    assert 'value="Books"' in select_html
    assert 'value="books"' not in select_html
    assert 'value="BOOKS"' not in select_html

    filtered = client.get("/items?category=BOOKS")
    assert filtered.status_code == 200
    listed = filtered.data.split(b'id="listed-items-heading"', 1)[1]
    assert b"Book A" in listed
    assert b"Book B" in listed
    assert b"Book C" in listed
    assert b"Calculator" not in listed
