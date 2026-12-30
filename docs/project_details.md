# BorrowBox – Project Details

**Tagline:** Borrow More. Buy Less. Share Better.

## 1. Project Description

BorrowBox is a community-based item lending web application that connects people
who own reusable items with community members who need them temporarily.
Examples of shareable items include scientific calculators, books, laptops,
sports equipment, umbrellas, tools, and projectors.

The project is built as a two-module collaborative DevOps assignment using
Python, Flask, SQLite, Pytest, Git, and GitHub.

## 2. Problem Statement

People often buy items they only need for a short period, even though other
members of their community already own those items and rarely use them.
BorrowBox reduces unnecessary purchases by making it simple to list, discover,
request, lend, and return reusable items.

## 3. Objectives

- Allow users to list items they are willing to lend.
- Enable community members to discover and search available items.
- Allow users to submit borrowing requests for available items.
- Enable item owners to approve or reject borrowing requests.
- Track active borrowings and confirm item returns.
- Encourage reuse and reduce unnecessary spending.
- Demonstrate clean collaborative development using Git and GitHub workflows.

## 4. Functional Modules

### Module 1 – Item Management

- **Assigned to:** Student 1 – Kotyada Sujitha (`24PA1A05C9`)
- **GitHub Issue:** #1
- **Source file:** `src/item_management.py`
- **Tests:** `tests/test_items.py`
- **Responsibilities:**
  - Add new items.
  - View listed items.
  - Edit item details.
  - Delete item listings.
  - Search items by keyword.
  - Filter items by category.
  - Manage item availability.

### Module 2 – Borrowing Management

- **Assigned to:** Student 2 – L.Rupa Sri (`24PA1A05D5`)
- **GitHub Issue:** #2
- **Source file:** `src/borrowing_management.py`
- **Tests:** `tests/test_borrowing.py`
- **Responsibilities:**
  - Create borrowing requests.
  - View incoming requests for an owner.
  - Approve borrowing requests.
  - Reject borrowing requests.
  - Track active borrowings.
  - Confirm item returns.
  - View borrowing history.

## 5. Application Workflow

1. An item owner lists an item (default availability: `available`).
2. Another member searches or browses for the item.
3. The member submits a borrowing request (default status: `pending`).
4. The item owner reviews incoming requests and either approves or rejects.
5. When a request is **approved**, the item's availability changes to `borrowed`.
6. When a request is **rejected**, the item's availability remains unchanged.
7. After the borrower returns the item, the owner confirms the return.
8. The request status changes to `returned`, and the item's availability returns to `available`.

## 6. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS |
| Backend | Python, Flask |
| Database | SQLite (standard library `sqlite3`) |
| Testing | Pytest |
| Version Control | Git |
| Collaboration | GitHub (Issues, Feature Branches, Pull Requests) |

## 7. Team Collaboration Workflow

| Role | Name | Roll Number | Assignment |
|---|---|---|---|
| Student 1 (Repo Owner) | Kotyada Sujitha | 24PA1A05C9 | Issue #1 – Item Management |
| Student 2 (Collaborator) | L.Rupa Sri | 24PA1A05D5 | Issue #2 – Borrowing Management |

Recommended Git workflow:

1. Start from an updated `main` branch containing the project foundation.
2. Create a separate feature branch per module:
   - Student 1: e.g., `feature/item-management`
   - Student 2: e.g., `feature/borrowing-management`
3. Implement only your assigned module and its unit tests on your branch.
4. Make small, meaningful commit messages referencing the relevant issue.
5. Push your feature branch and open a Pull Request targeting `main`.
6. Review each other's Pull Requests and resolve any review comments.
7. Deliberately demonstrate and resolve a real Git merge conflict using `TASKS.md`.
8. Merge approved Pull Requests into `main` and verify the integrated application.

## 8. Business Rules

1. Every listed item starts with availability `available`.
2. Required item fields (`name`, `category`, `owner`) cannot be empty.
3. A user cannot submit a borrowing request for their own item.
4. Borrowing requests can only be created for items that exist and are currently `available`.
5. Every new borrowing request starts with status `pending`.
6. Only the item's owner can approve a request, reject a request, or confirm a return.
7. Only a `pending` request can be approved or rejected.
8. Approving a request marks the request as `approved` and the item as `borrowed` in the same transaction.
9. Rejecting a request marks the request as `rejected` without changing the item's availability.
10. Only an `approved` request can be marked as `returned`.
11. Confirming a return marks the request as `returned` and restores the item's availability to `available` in the same transaction.
12. Items that are currently `borrowed` cannot be deleted.
