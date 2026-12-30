"""Module 2 – Borrowing Management (Student 2: L.Rupa Sri).

GitHub Issue: #2

This file defines the agreed interface contract for the Borrowing Management
module. Implement these functions on a separate Git feature branch using the
shared database helper from ``src.database`` (``get_connection``).

See ``docs/database_design.md`` for the complete interface contract and rules.
"""

# Example import to use when implementing this module:
# from src.database import get_connection


def create_request(item_id, borrower):
    """Create a new borrowing request for an available item.

    Parameters:
        item_id (int): ID of the item being requested.
        borrower (str): Name or identifier of the requesting member.

    Returns:
        int | dict: Created request ID or request record.

    Business Rules:
        - The item must exist and have availability ``'available'``.
        - A user cannot request their own item (``borrower != owner``).
        - Copy the item's ``owner`` into the request record.
        - New requests default to status ``'pending'``.
    """
    raise NotImplementedError(
        "TODO (Student 2 / Issue #2): Implement create_request()."
    )


def get_requests_for_owner(owner):
    """Retrieve incoming borrowing requests for a given item owner.

    Parameters:
        owner (str): Name or identifier of the item owner.

    Returns:
        list[dict] | list[sqlite3.Row]: Borrowing requests belonging to ``owner``.
    """
    raise NotImplementedError(
        "TODO (Student 2 / Issue #2): Implement get_requests_for_owner()."
    )


def approve_request(request_id, owner):
    """Approve a pending borrowing request and mark the item as borrowed.

    Parameters:
        request_id (int): ID of the borrowing request.
        owner (str): Owner performing the approval.

    Returns:
        bool: True if the request was approved, False otherwise.

    Business Rules:
        - Only the item's owner may approve the request.
        - Request status must currently be ``'pending'``.
        - The associated item must currently be ``'available'``.
        - Update request status to ``'approved'`` and item availability to
          ``'borrowed'`` within the same transaction.
    """
    raise NotImplementedError(
        "TODO (Student 2 / Issue #2): Implement approve_request()."
    )


def reject_request(request_id, owner):
    """Reject a pending borrowing request.

    Parameters:
        request_id (int): ID of the borrowing request.
        owner (str): Owner performing the rejection.

    Returns:
        bool: True if the request was rejected, False otherwise.

    Business Rules:
        - Only the item's owner may reject the request.
        - Request status must currently be ``'pending'``.
        - Update request status to ``'rejected'`` without changing item
          availability.
    """
    raise NotImplementedError(
        "TODO (Student 2 / Issue #2): Implement reject_request()."
    )


def confirm_return(request_id, owner):
    """Confirm that a borrowed item has been returned.

    Parameters:
        request_id (int): ID of the approved borrowing request.
        owner (str): Owner confirming the return.

    Returns:
        bool: True if the return was confirmed, False otherwise.

    Business Rules:
        - Only the item's owner may confirm the return.
        - Request status must currently be ``'approved'``.
        - Update request status to ``'returned'`` and item availability back to
          ``'available'`` within the same transaction.
    """
    raise NotImplementedError(
        "TODO (Student 2 / Issue #2): Implement confirm_return()."
    )


def get_borrowing_history(user):
    """Retrieve borrowing history involving the given user.

    Parameters:
        user (str): Name or identifier of the user (as borrower or owner).

    Returns:
        list[dict] | list[sqlite3.Row]: Matching borrowing request records.
    """
    raise NotImplementedError(
        "TODO (Student 2 / Issue #2): Implement get_borrowing_history()."
    )
