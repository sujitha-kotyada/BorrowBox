# BorrowBox – Database Design & Module Interface Contracts

BorrowBox uses a **single shared SQLite database** managed through
`src/database.py`. Both modules must reuse `get_connection()` instead of
creating separate database files.

---

## 1. Table Structures

### Table: `items`

Stores all reusable items listed by community members.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique identifier for the item. |
| `name` | `TEXT` | `NOT NULL` | Display name of the item. |
| `description` | `TEXT` | Nullable | Optional details about the item. |
| `category` | `TEXT` | `NOT NULL` | Item category (e.g., Books, Electronics, Tools). |
| `owner` | `TEXT` | `NOT NULL` | Name or identifier of the item owner. |
| `availability` | `TEXT` | `NOT NULL DEFAULT 'available'`, `CHECK (availability IN ('available', 'borrowed'))` | Current lending availability. |

### Table: `borrowing_requests`

Stores borrowing requests and tracks their lifecycle.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique identifier for the request. |
| `item_id` | `INTEGER` | `NOT NULL`, `FOREIGN KEY (item_id) REFERENCES items(id)` | Item being requested. |
| `borrower` | `TEXT` | `NOT NULL` | Name or identifier of the requester. |
| `owner` | `TEXT` | `NOT NULL` | Name or identifier of the item owner. |
| `status` | `TEXT` | `NOT NULL DEFAULT 'pending'`, `CHECK (status IN ('pending', 'approved', 'rejected', 'returned'))` | Current status of the request. |

---

## 2. Relationships

- **One-to-Many:** One row in `items` can be referenced by zero or more rows in
  `borrowing_requests` via `borrowing_requests.item_id -> items.id`.
- **Foreign-Key Enforcement:** `get_connection()` executes
  `PRAGMA foreign_keys = ON;` on every connection so SQLite rejects requests
  pointing to a non-existent `item_id` and prevents deleting items that still
  have referencing rows in `borrowing_requests`.

```text
items (1) ────────< (N) borrowing_requests
   id  ◄────────────── item_id
```

---

## 3. Allowed Status & Availability Values

### `items.availability`

| Value | Meaning |
|---|---|
| `available` | Item can be requested for borrowing (default). |
| `borrowed` | Item is currently lent out under an approved request. |

### `borrowing_requests.status`

| Value | Meaning |
|---|---|
| `pending` | Request submitted and waiting for owner decision (default). |
| `approved` | Owner approved the request; item availability becomes `borrowed`. |
| `rejected` | Owner rejected the request; item availability stays unchanged. |
| `returned` | Owner confirmed item return; item availability returns to `available`. |

Valid status transitions:

```text
pending ──► approved ──► returned
   └──► rejected
```

---

## 4. Module Interface Contracts

These interfaces are agreed upon before parallel development so both modules
can be implemented independently on separate branches and integrated smoothly.

### Module 1 – `src/item_management.py` (Student 1 / Issue #1)

| Function | Parameters | Expected Return | Business Rules |
|---|---|---|---|
| `add_item(name, description, category, owner)` | `name: str`, `description: str \| None`, `category: str`, `owner: str` | Created item ID (`int`) or item record (`dict`) | `name`, `category`, and `owner` must be non-empty. Availability defaults to `'available'`. |
| `get_all_items()` | None | `list[dict]` or `list[sqlite3.Row]` | Return all items ordered consistently (e.g., by `id ASC`). |
| `search_items(keyword)` | `keyword: str` | `list[dict]` or `list[sqlite3.Row]` | Case-insensitive match against item `name` (and optionally `description`/`category`). Use parameterized SQL. |
| `update_item(item_id, name, description, category)` | `item_id: int`, `name: str`, `description: str \| None`, `category: str` | `bool` (`True` if updated, `False` if not found) | `name` and `category` must be non-empty. Does not overwrite `owner` or `availability`. |
| `delete_item(item_id)` | `item_id: int` | `bool` (`True` if deleted, `False` if not found) | Must not delete an item whose availability is `'borrowed'`. Respect foreign-key references in `borrowing_requests`. |

### Module 2 – `src/borrowing_management.py` (Student 2 / Issue #2)

| Function | Parameters | Expected Return | Business Rules |
|---|---|---|---|
| `create_request(item_id, borrower)` | `item_id: int`, `borrower: str` | Created request ID (`int`) or request record (`dict`) | Item must exist and be `'available'`. `borrower` must differ from the item's `owner`. Copy `owner` from `items`. Status defaults to `'pending'`. |
| `get_requests_for_owner(owner)` | `owner: str` | `list[dict]` or `list[sqlite3.Row]` | Return all borrowing requests where `owner` matches the given user. |
| `approve_request(request_id, owner)` | `request_id: int`, `owner: str` | `bool` (`True` if approved, `False` otherwise) | Only the item's owner may approve. Request must be `'pending'` and item must be `'available'`. Set request status to `'approved'` and item availability to `'borrowed'` in one transaction. |
| `reject_request(request_id, owner)` | `request_id: int`, `owner: str` | `bool` (`True` if rejected, `False` otherwise) | Only the item's owner may reject. Request must be `'pending'`. Set status to `'rejected'`; do not change item availability. |
| `confirm_return(request_id, owner)` | `request_id: int`, `owner: str` | `bool` (`True` if confirmed, `False` otherwise) | Only the item's owner may confirm return. Request must be `'approved'`. Set status to `'returned'` and item availability to `'available'` in one transaction. |
| `get_borrowing_history(user)` | `user: str` | `list[dict]` or `list[sqlite3.Row]` | Return borrowing requests involving `user` (as either `borrower` or `owner`). |

> **Integration Note:** Before finalizing PRs, confirm whether functions return
> `dict` or `sqlite3.Row` and `int` IDs consistently so Flask routes and tests
> can consume both modules seamlessly.

---

## 5. Database Usage Instructions

### Initialize the Database Manually

From the `BorrowBox/` repository root:

```bash
python -m src.database
```

This creates `borrowbox.db` (ignored by `.gitignore`) if it does not already
exist. Running it multiple times is safe and never deletes existing records.

### Connect from Either Module

```python
from src.database import get_connection

conn = get_connection()
try:
    with conn:
        rows = conn.execute("SELECT * FROM items").fetchall()
finally:
    conn.close()
```

### Key Guidelines

1. Always use parameterized queries (`?` placeholders) rather than string
   formatting.
2. Wrap multi-table updates (such as approving a request or confirming a return)
   inside `with conn:` so both changes commit or roll back atomically.
3. Always close the connection in a `finally` block (Python's `with conn:`
   commits transactions but does not close the connection).
4. In pytest unit tests, pass a temporary file path (`tmp_path / "test.db"`) or
   `":memory:"` to `init_db(db_path)` and `get_connection(db_path)` so tests
   never modify the local development database.
