"""Flask application for BorrowBox.

Initializes the Flask app, configures template and static directories,
initializes the shared SQLite database, and serves the landing page,
Item Management pages/routes (Module 1), and the Borrowing Requests
placeholder page (Module 2).
"""

import os
import secrets
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from src.database import DEFAULT_DB_PATH, init_db
from src.item_management import (
    add_item,
    delete_item,
    filter_items_by_category,
    get_all_items,
    search_items,
    update_item,
)

BASE_DIR = Path(__file__).resolve().parent


def _get_categories(all_items):
    """Return sorted unique category names deduplicated case-insensitively."""
    unique = {}
    for item in all_items:
        category = item["category"]
        key = category.lower()
        if key not in unique:
            unique[key] = category
    return sorted(unique.values(), key=str.lower)


def create_app(db_path=None):
    """Create and configure the BorrowBox Flask application.

    Note:
        Passing ``db_path`` initializes that SQLite file, while
        ``src.item_management`` functions read ``src.database.DEFAULT_DB_PATH``
        via ``get_connection()``. Callers using an isolated database should
        also point ``src.database.DEFAULT_DB_PATH`` to the same path.
    """
    flask_app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )

    database_path = DEFAULT_DB_PATH if db_path is None else db_path
    flask_app.config["DATABASE"] = str(database_path)
    # Deployments should configure a persistent SECRET_KEY via the environment.
    flask_app.config["SECRET_KEY"] = (
        os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    )

    # Ensure the shared SQLite tables exist without deleting existing data.
    init_db(database_path)

    @flask_app.route("/")
    def index():
        """Render the BorrowBox landing page."""
        return render_template("index.html")

    # Module 1 – Item Management (Student 1 / Issue #1).
    # Keep endpoint name 'items_placeholder' so existing links stay valid.
    @flask_app.route("/items", endpoint="items_placeholder")
    def items_page():
        """Display all items with optional search, category filter, and edit mode."""
        keyword = request.args.get("q", "").strip()
        selected_category = request.args.get("category", "").strip()
        edit_id_raw = request.args.get("edit", "").strip()

        try:
            all_items = get_all_items()
        except RuntimeError:
            flash("Unable to load items right now. Please try again later.", "error")
            return render_template(
                "items.html",
                items=[],
                categories=[],
                keyword=keyword,
                selected_category=selected_category,
                item_to_edit=None,
            )

        categories = _get_categories(all_items)
        items = all_items

        try:
            if keyword:
                items = search_items(keyword)
                if selected_category:
                    items = [
                        item
                        for item in items
                        if item["category"].lower() == selected_category.lower()
                    ]
            elif selected_category:
                items = filter_items_by_category(selected_category)
        except ValueError as exc:
            flash(str(exc), "error")
            items = all_items
        except RuntimeError:
            flash("Unable to filter items right now. Please try again later.", "error")
            items = all_items

        item_to_edit = None
        if edit_id_raw:
            try:
                edit_id = int(edit_id_raw)
                item_to_edit = next(
                    (item for item in all_items if item["id"] == edit_id),
                    None,
                )
                if item_to_edit is None:
                    flash(f"Item with ID {edit_id} was not found.", "error")
            except ValueError:
                flash("Invalid item ID for editing.", "error")

        return render_template(
            "items.html",
            items=items,
            categories=categories,
            keyword=keyword,
            selected_category=selected_category,
            item_to_edit=item_to_edit,
        )

    @flask_app.route("/items/add", methods=["POST"])
    def add_item_route():
        """Handle form submission to add a new item."""
        name = request.form.get("name", "")
        description = request.form.get("description", "")
        category = request.form.get("category", "")
        owner = request.form.get("owner", "")

        try:
            item_id = add_item(name, description, category, owner)
            flash(f"Item added successfully (ID #{item_id}).", "success")
        except ValueError as exc:
            flash(str(exc), "error")
        except RuntimeError:
            flash("Unable to add item right now. Please try again later.", "error")

        return redirect(url_for("items_placeholder"))

    @flask_app.route("/items/<int:item_id>/edit", methods=["POST"])
    def edit_item_route(item_id):
        """Handle form submission to update an existing item."""
        name = request.form.get("name", "")
        description = request.form.get("description", "")
        category = request.form.get("category", "")

        try:
            update_item(item_id, name, description, category)
            flash("Item updated successfully.", "success")
        except (ValueError, LookupError) as exc:
            flash(str(exc), "error")
        except RuntimeError:
            flash("Unable to update item right now. Please try again later.", "error")

        return redirect(url_for("items_placeholder"))

    @flask_app.route("/items/<int:item_id>/delete", methods=["POST"])
    def delete_item_route(item_id):
        """Handle request to delete an item listing."""
        try:
            delete_item(item_id)
            flash("Item deleted successfully.", "success")
        except (ValueError, LookupError) as exc:
            flash(str(exc), "error")
        except RuntimeError:
            flash("Unable to delete item right now. Please try again later.", "error")

        return redirect(url_for("items_placeholder"))

    # Placeholder page for Module 2 – Borrowing Management (Student 2 / Issue #2).
    @flask_app.route("/requests")
    def requests_placeholder():
        """Render placeholder page for Borrowing Requests."""
        return render_template("requests.html")

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
