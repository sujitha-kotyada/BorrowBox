"""Minimal Flask application foundation for BorrowBox.

Initializes the Flask app, configures template and static directories,
initializes the shared SQLite database, and serves the landing page plus
simple placeholder pages for Module 1 and Module 2.
"""

from pathlib import Path

from flask import Flask, render_template

try:
    from src.database import DEFAULT_DB_PATH, init_db
except ImportError:
    from database import DEFAULT_DB_PATH, init_db

BASE_DIR = Path(__file__).resolve().parent


def create_app(db_path=None):
    """Create and configure the BorrowBox Flask application."""
    flask_app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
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

    # Placeholder page for Module 2 – Borrowing Management (Student 2 / Issue #2).
    @flask_app.route("/requests")
    def requests_placeholder():
        """Render placeholder page for Borrowing Requests."""
        return render_template("requests.html")

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
