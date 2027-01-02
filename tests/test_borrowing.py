"""Borrowing lifecycle tests against isolated SQLite databases."""

from pathlib import Path
from uuid import uuid4

import pytest

from src import borrowing_management, database


@pytest.fixture
def db_path(monkeypatch):
    """Initialize a fresh database and route module connections to it."""
    path = Path(__file__).resolve().parent.parent / f".borrowbox-test-{uuid4().hex}.db"
    database.init_db(path)
    monkeypatch.setattr(
        borrowing_management, "get_connection", lambda: database.get_connection(path)
    )
    yield path
    path.unlink(missing_ok=True)


@pytest.fixture
def item_id(db_path):
    """Insert one available item owned by Alice."""
    conn = database.get_connection(db_path)
    try:
        with conn:
            cursor = conn.execute(
                """INSERT INTO items (name, description, category, owner)
                   VALUES (?, ?, ?, ?)""",
                ("Projector", "HDMI projector", "Electronics", "Alice"),
            )
            return cursor.lastrowid
    finally:
        conn.close()


def _request_status(path, request_id):
    conn = database.get_connection(path)
    try:
        return conn.execute(
            "SELECT status FROM borrowing_requests WHERE id = ?", (request_id,)
        ).fetchone()["status"]
    finally:
        conn.close()


def _availability(path, item_id):
    conn = database.get_connection(path)
    try:
        return conn.execute(
            "SELECT availability FROM items WHERE id = ?", (item_id,)
        ).fetchone()["availability"]
    finally:
        conn.close()


def test_create_request_and_retrieve_owner_requests_and_history(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")

    requests = borrowing_management.get_requests_for_owner("Alice")
    assert requests == [
        {
            "id": request_id,
            "item_id": item_id,
            "item_name": "Projector",
            "borrower": "Bob",
            "owner": "Alice",
            "status": "pending",
        }
    ]
    assert borrowing_management.get_borrowing_history("Bob") == requests
    assert borrowing_management.get_borrowing_history("Alice") == requests


def test_owner_request_list_matches_username_case_insensitively(db_path, item_id):
    borrowing_management.create_request(item_id, "Bob")

    requests = borrowing_management.get_requests_for_owner("alice")
    assert len(requests) == 1
    assert requests[0]["owner"] == "Alice"


def test_mixed_case_owner_can_approve_request(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")

    assert borrowing_management.approve_request(request_id, "aLiCe")
    assert _request_status(db_path, request_id) == "approved"
    assert _availability(db_path, item_id) == "borrowed"


def test_mixed_case_owner_can_reject_request(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")

    assert borrowing_management.reject_request(request_id, "aLiCe")
    assert _request_status(db_path, request_id) == "rejected"
    assert _availability(db_path, item_id) == "available"


def test_mixed_case_owner_can_confirm_return(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")
    assert borrowing_management.approve_request(request_id, "Alice")

    assert borrowing_management.confirm_return(request_id, "aLiCe")
    assert _request_status(db_path, request_id) == "returned"
    assert _availability(db_path, item_id) == "available"


def test_borrowing_history_lookup_matches_mixed_case_users(db_path, item_id):
    borrowing_management.create_request(item_id, "Bob")

    assert len(borrowing_management.get_borrowing_history("bOb")) == 1
    assert len(borrowing_management.get_borrowing_history("aLiCe")) == 1


@pytest.mark.parametrize(
    ("item_value", "borrower", "message"),
    [
        (0, "Bob", "item_id"),
        (1, "  ", "borrower"),
        (1, "Alice", "own item"),
        (999, "Bob", "does not exist"),
    ],
)
def test_create_request_rejects_invalid_inputs_and_items(
    db_path, item_id, item_value, borrower, message
):
    if item_value == 1:
        item_value = item_id
    with pytest.raises(ValueError, match=message):
        borrowing_management.create_request(item_value, borrower)


def test_create_request_rejects_unavailable_and_duplicate_active_requests(db_path, item_id):
    first_id = borrowing_management.create_request(item_id, "Bob")
    with pytest.raises(ValueError, match="already have an active"):
        borrowing_management.create_request(item_id, "Bob")
    assert first_id > 0

    conn = database.get_connection(db_path)
    try:
        with conn:
            conn.execute("UPDATE items SET availability = 'borrowed' WHERE id = ?", (item_id,))
    finally:
        conn.close()
    with pytest.raises(ValueError, match="not available"):
        borrowing_management.create_request(item_id, "Carol")


def test_approve_request_checks_owner_status_and_item_availability(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")

    assert not borrowing_management.approve_request(request_id, "Mallory")
    assert _request_status(db_path, request_id) == "pending"
    assert borrowing_management.approve_request(request_id, "Alice")
    assert _request_status(db_path, request_id) == "approved"
    assert _availability(db_path, item_id) == "borrowed"
    assert not borrowing_management.approve_request(request_id, "Alice")


def test_only_one_pending_request_can_borrow_an_item(db_path, item_id):
    first_id = borrowing_management.create_request(item_id, "Bob")
    second_id = borrowing_management.create_request(item_id, "Carol")

    assert borrowing_management.approve_request(first_id, "Alice")
    assert not borrowing_management.approve_request(second_id, "Alice")
    assert _request_status(db_path, second_id) == "pending"
    assert _availability(db_path, item_id) == "borrowed"


def test_reject_request_does_not_change_item_availability(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")

    assert not borrowing_management.reject_request(request_id, "Mallory")
    assert borrowing_management.reject_request(request_id, "Alice")
    assert _request_status(db_path, request_id) == "rejected"
    assert _availability(db_path, item_id) == "available"
    assert not borrowing_management.reject_request(request_id, "Alice")


def test_confirm_return_restores_availability_atomically(db_path, item_id):
    request_id = borrowing_management.create_request(item_id, "Bob")
    assert not borrowing_management.confirm_return(request_id, "Alice")
    assert borrowing_management.approve_request(request_id, "Alice")

    assert not borrowing_management.confirm_return(request_id, "Mallory")
    assert borrowing_management.confirm_return(request_id, "Alice")
    assert _request_status(db_path, request_id) == "returned"
    assert _availability(db_path, item_id) == "available"
    assert not borrowing_management.confirm_return(request_id, "Alice")


@pytest.mark.parametrize("operation", [
    lambda request_id: borrowing_management.approve_request(request_id, "Alice"),
    lambda request_id: borrowing_management.reject_request(request_id, "Alice"),
    lambda request_id: borrowing_management.confirm_return(request_id, "Alice"),
])
def test_nonexistent_request_operations_return_false(db_path, operation):
    assert operation(9999) is False


@pytest.mark.parametrize("value", [0, -1, True, "1"])
def test_lifecycle_operations_validate_request_ids(db_path, value):
    with pytest.raises(ValueError, match="positive integer"):
        borrowing_management.approve_request(value, "Alice")


def test_requests_page_and_create_route_use_isolated_database(db_path, item_id, monkeypatch):
    monkeypatch.setattr(
        "src.app.borrowing_management.get_connection",
        lambda: database.get_connection(db_path),
    )
    from src.app import create_app

    app = create_app(db_path)
    app.config.update(TESTING=True)
    client = app.test_client()

    page = client.get("/requests?owner=Alice")
    assert page.status_code == 200
    assert b"Projector" in page.data
    response = client.post(
        "/requests/create",
        data={"item_id": str(item_id), "borrower": "Bob", "owner": "Alice"},
    )
    assert response.status_code == 302
    assert "owner=Alice" in response.headers["Location"]
    requests = borrowing_management.get_requests_for_owner("Alice")
    assert len(requests) == 1

    response = client.post(
        f"/requests/{requests[0]['id']}/approve", data={"owner": "Alice"}
    )
    assert response.status_code == 302
    assert _request_status(db_path, requests[0]["id"]) == "approved"
    assert _availability(db_path, item_id) == "borrowed"
