"""Initial tests for Module 2 – Borrowing Management (Student 2 / Issue #2).

Module functionality is not implemented yet. Keep placeholder tests skipped
until Student 2 implements ``src/borrowing_management.py``.
"""

import pytest

from src import borrowing_management


EXPECTED_FUNCTIONS = (
    "create_request",
    "get_requests_for_owner",
    "approve_request",
    "reject_request",
    "confirm_return",
    "get_borrowing_history",
)


def test_borrowing_management_interface_defined():
    """Verify the agreed Module 2 interface functions are defined."""
    for func_name in EXPECTED_FUNCTIONS:
        assert callable(getattr(borrowing_management, func_name))


@pytest.mark.skip(reason="Pending Module 2 implementation (Student 2 / Issue #2)")
def test_create_and_view_requests():
    """TODO: Test creating borrowing requests and viewing incoming requests."""


@pytest.mark.skip(reason="Pending Module 2 implementation (Student 2 / Issue #2)")
def test_approve_and_reject_request():
    """TODO: Test approving/rejecting requests and availability updates."""


@pytest.mark.skip(reason="Pending Module 2 implementation (Student 2 / Issue #2)")
def test_confirm_return_and_history():
    """TODO: Test confirming item returns and viewing borrowing history."""
