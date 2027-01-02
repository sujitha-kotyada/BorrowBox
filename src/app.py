"""Flask application for the BorrowBox shared database and web pages.

Initializes the shared SQLite database and serves the landing page, item
placeholder, and borrowing request workflows.
"""

from pathlib import Path
import os
import secrets

from flask import Flask, flash, redirect, render_template, request, url_for

try:
    from src.database import DEFAULT_DB_PATH, get_connection, init_db
    from src import borrowing_management
except ImportError:
    from database import DEFAULT_DB_PATH, get_connection, init_db
    import borrowing_management

BASE_DIR = Path(__file__).resolve().parent


def create_app(db_path=None):
    """Create and configure the BorrowBox Flask application."""
    flask_app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    flask_app.config["SECRET_KEY"] = (
        os.environ.get("BORROWBOX_SECRET_KEY") or secrets.token_hex(32)
    )

    database_path = DEFAULT_DB_PATH if db_path is None else db_path
    flask_app.config["DATABASE"] = str(database_path)

    # Ensure the shared SQLite tables exist without deleting existing data.
    init_db(database_path)

    @flask_app.route("/")
    def index():
        """Render the BorrowBox landing page."""
        return render_template("index.html")

    # Placeholder page for Module 1 – Item Management (Student 1 / Issue #1).
    @flask_app.route("/items")
    def items_placeholder():
        """Render placeholder page for Item Management."""
        return render_template("items.html")

    @flask_app.route("/requests")
    def requests_placeholder():
        """Show available items and incoming requests for the entered owner."""
        owner = request.args.get("owner", "").strip()
        conn = get_connection(database_path)
        try:
            available_items = [
                dict(row)
                for row in conn.execute(
                    """SELECT id, name, description, category, owner
                       FROM items WHERE availability = 'available' ORDER BY id ASC"""
                ).fetchall()
            ]
        finally:
            conn.close()
        owner_requests = (
            borrowing_management.get_requests_for_owner(owner) if owner else []
        )
        user_history = (
            borrowing_management.get_borrowing_history(owner) if owner else []
        )
        return render_template(
            "requests.html",
            owner=owner,
            available_items=available_items,
            owner_requests=owner_requests,
            user_history=user_history,
        )

    @flask_app.route("/requests/create", methods=["POST"])
    def create_borrowing_request():
        """Submit a borrowing request from the request page form."""
        try:
            item_id = int(request.form.get("item_id", ""))
            borrower = request.form.get("borrower", "")
            borrowing_management.create_request(item_id, borrower)
            flash("Borrowing request submitted.", "success")
        except (ValueError, TypeError) as exc:
            flash(str(exc) or "Enter a valid item ID.", "error")
        return redirect(
            url_for("requests_placeholder", owner=request.form.get("owner", ""))
        )

    @flask_app.route("/requests/<int:request_id>/<action>", methods=["POST"])
    def update_borrowing_request(request_id, action):
        """Apply one of the owner's supported request lifecycle actions."""
        owner = request.form.get("owner", "")
        operations = {
            "approve": borrowing_management.approve_request,
            "reject": borrowing_management.reject_request,
            "return": borrowing_management.confirm_return,
        }
        operation = operations.get(action)
        if operation is None:
            flash("That borrowing action is not supported.", "error")
        else:
            try:
                if operation(request_id, owner):
                    flash("Borrowing request updated.", "success")
                else:
                    flash(
                        "The request could not be updated; check its owner and status.",
                        "error",
                    )
            except ValueError as exc:
                flash(str(exc), "error")
        return redirect(url_for("requests_placeholder", owner=owner))

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
