"""Inventory management application built with Flask and SQLite."""

import math
import os
import re
import secrets
from functools import wraps
from pathlib import Path
from urllib.parse import urljoin, urlparse

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

import db

BASE_DIR = Path(__file__).resolve().parent

STATUS_SQL = """
    CASE
        WHEN i.stock = 0 THEN 'out'
        WHEN i.stock <= i.min_stock THEN 'low'
        ELSE 'in'
    END AS status
"""

STATUS_FILTERS = {
    "in": "i.stock > i.min_stock",
    "low": "i.stock > 0 AND i.stock <= i.min_stock",
    "out": "i.stock = 0",
}


def is_safe_redirect(target):
    """Only allow redirects back to this application."""
    host = urlparse(request.host_url)
    destination = urlparse(urljoin(request.host_url, target))
    return destination.scheme in ("http", "https") and host.netloc == destination.netloc


def login_required(view):
    """Redirect anonymous visitors to the login page."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.get("user") is None:
            next_url = request.full_path if request.query_string else request.path
            return redirect(url_for("login", next=next_url))
        return view(*args, **kwargs)

    return wrapped_view


def get_csrf_token():
    """Return the session CSRF token, creating it when needed."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


def validate_item_form(form, categories):
    """Validate item input and return (cleaned data, errors)."""
    data = {
        "code": form.get("code", "").strip().upper(),
        "name": form.get("name", "").strip(),
        "category_id": form.get("category_id", "").strip(),
        "price": form.get("price", "").strip(),
        "stock": form.get("stock", "").strip(),
        "min_stock": form.get("min_stock", "").strip() or "5",
        "unit": form.get("unit", "").strip() or "pcs",
    }
    errors = {}

    if not data["code"]:
        errors["code"] = "Code is required."
    elif len(data["code"]) > 32:
        errors["code"] = "Code must be 32 characters or fewer."
    elif not re.fullmatch(r"[A-Z0-9._/-]+", data["code"]):
        errors["code"] = (
            "Code may only contain letters, numbers, dots, dashes, "
            "underscores, or slashes."
        )

    if not data["name"]:
        errors["name"] = "Name is required."
    elif len(data["name"]) > 120:
        errors["name"] = "Name must be 120 characters or fewer."

    valid_category_ids = {str(category["id"]) for category in categories}
    if not data["category_id"]:
        errors["category_id"] = "Category is required."
    elif data["category_id"] not in valid_category_ids:
        errors["category_id"] = "Select a valid category."
    else:
        data["category_id"] = int(data["category_id"])

    try:
        price = float(data["price"])
        if not math.isfinite(price) or price < 0:
            raise ValueError
        data["price"] = round(price, 2)
    except (TypeError, ValueError):
        errors["price"] = "Enter a valid price of 0 or greater."

    if not re.fullmatch(r"\d+", data["stock"]):
        errors["stock"] = "Enter a whole number of 0 or greater."
    else:
        data["stock"] = int(data["stock"])

    if not re.fullmatch(r"\d+", data["min_stock"]):
        errors["min_stock"] = "Enter a whole number of 0 or greater."
    else:
        data["min_stock"] = int(data["min_stock"])

    if len(data["unit"]) > 20:
        errors["unit"] = "Unit must be 20 characters or fewer."

    return data, errors


def validate_category_form(form):
    """Validate category input and return (cleaned data, errors)."""
    data = {
        "name": form.get("name", "").strip(),
        "description": form.get("description", "").strip(),
    }
    errors = {}

    if not data["name"]:
        errors["name"] = "Name is required."
    elif len(data["name"]) > 80:
        errors["name"] = "Name must be 80 characters or fewer."

    if len(data["description"]) > 255:
        errors["description"] = "Description must be 255 characters or fewer."

    return data, errors


def build_pagination(page, per_page, total, url_builder):
    """Build pagination metadata and a compact page link list."""
    pages = max(1, math.ceil(total / per_page)) if total else 1
    page = min(max(page, 1), pages)
    start = (page - 1) * per_page + 1 if total else 0
    end = min(page * per_page, total)

    visible = {1, pages}
    visible.update(range(max(1, page - 2), min(pages, page + 2) + 1))

    links = []
    previous_number = 0
    for number in sorted(visible):
        if previous_number and number - previous_number > 1:
            links.append({"ellipsis": True})
        links.append(
            {
                "number": number,
                "url": url_builder(number),
                "current": number == page,
            }
        )
        previous_number = number

    return {
        "page": page,
        "pages": pages,
        "total": total,
        "per_page": per_page,
        "start": start,
        "end": end,
        "links": links,
        "prev_url": url_builder(page - 1) if page > 1 else None,
        "next_url": url_builder(page + 1) if page < pages else None,
    }


def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me"),
        DATABASE=os.environ.get("DATABASE_PATH", str(BASE_DIR / "inventory.db")),
        CSRF_ENABLED=True,
        SEED=True,
        ITEMS_PER_PAGE=10,
    )
    if test_config:
        app.config.update(test_config)

    database_is_new = not Path(app.config["DATABASE"]).exists()

    db.init_app(app)
    with app.app_context():
        db.init_db()
        if app.config["SEED"]:
            db.seed_db(fresh=database_is_new)

    # ------------------------------------------------------------------ helpers
    @app.template_filter("idr")
    def idr_filter(value):
        try:
            amount = round(float(value))
        except (TypeError, ValueError):
            amount = 0
        return "Rp " + f"{amount:,}".replace(",", ".")

    @app.template_filter("status_label")
    def status_label_filter(value):
        return {
            "in": "In stock",
            "low": "Low stock",
            "out": "Out of stock",
        }.get(value, "Unknown")

    @app.context_processor
    def inject_helpers():
        return {"csrf_token": get_csrf_token}

    # ------------------------------------------------------------- request hooks
    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = None
        if user_id is not None:
            g.user = db.get_db().execute(
                "SELECT id, username FROM users WHERE id = ?", (user_id,)
            ).fetchone()

    @app.before_request
    def protect_from_csrf():
        if request.method == "POST" and app.config["CSRF_ENABLED"]:
            expected = session.get("csrf_token")
            provided = request.form.get("csrf_token", "")
            if not expected or not secrets.compare_digest(expected, provided):
                abort(
                    400,
                    description=(
                        "The form expired or the security token is invalid. "
                        "Reload the page and try again."
                    ),
                )

    # -------------------------------------------------------------- auth routes
    @app.get("/")
    def index():
        return redirect(url_for("dashboard") if g.user else url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.user is not None:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            user = db.get_db().execute(
                "SELECT * FROM users WHERE username = ? COLLATE NOCASE", (username,)
            ).fetchone()

            if user is None or not check_password_hash(
                user["password_hash"], password
            ):
                flash("Invalid username or password.", "error")
            else:
                session.clear()
                session["user_id"] = user["id"]
                session["csrf_token"] = secrets.token_hex(32)
                target = request.args.get("next") or request.form.get("next")
                if target and is_safe_redirect(target):
                    return redirect(target)
                return redirect(url_for("dashboard"))

        return render_template("login.html")

    @app.post("/logout")
    @login_required
    def logout():
        session.clear()
        flash("You have been signed out.", "info")
        return redirect(url_for("login"))

    # --------------------------------------------------------- dashboard route
    @app.get("/dashboard")
    @login_required
    def dashboard():
        database = db.get_db()
        stats = database.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM items) AS total_items,
                (SELECT COUNT(*) FROM categories) AS total_categories,
                (SELECT COALESCE(SUM(price * stock), 0) FROM items) AS total_value,
                (SELECT COUNT(*) FROM items WHERE stock <= min_stock)
                    AS attention_count
            """
        ).fetchone()

        attention_items = database.execute(
            f"""
            SELECT i.*, c.name AS category_name, {STATUS_SQL}
            FROM items i
            JOIN categories c ON c.id = i.category_id
            WHERE i.stock <= i.min_stock
            ORDER BY
                CASE WHEN i.stock = 0 THEN 0 ELSE 1 END,
                i.stock ASC,
                i.name COLLATE NOCASE
            LIMIT 5
            """
        ).fetchall()

        recent_items = database.execute(
            f"""
            SELECT i.*, c.name AS category_name, {STATUS_SQL}
            FROM items i
            JOIN categories c ON c.id = i.category_id
            ORDER BY i.created_at DESC, i.id DESC
            LIMIT 5
            """
        ).fetchall()

        return render_template(
            "dashboard.html",
            stats=stats,
            attention_items=attention_items,
            recent_items=recent_items,
        )

    # ------------------------------------------------------------- item routes
    @app.get("/items")
    @login_required
    def items():
        database = db.get_db()
        query = request.args.get("q", "").strip()
        raw_category = request.args.get("category_id", "").strip()
        selected_category = raw_category if raw_category.isdigit() else ""
        selected_status = request.args.get("status", "").strip()
        if selected_status not in STATUS_FILTERS:
            selected_status = ""
        page = max(request.args.get("page", 1, type=int) or 1, 1)

        clauses = []
        params = []

        if query:
            clauses.append("(i.name LIKE ? OR i.code LIKE ?)")
            like = f"%{query}%"
            params.extend([like, like])

        if selected_category:
            clauses.append("i.category_id = ?")
            params.append(int(selected_category))

        if selected_status:
            clauses.append(STATUS_FILTERS[selected_status])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

        total = database.execute(
            f"SELECT COUNT(*) FROM items i {where_sql}", params
        ).fetchone()[0]

        per_page = app.config["ITEMS_PER_PAGE"]
        pagination = build_pagination(
            page,
            per_page,
            total,
            lambda target: url_for(
                "items",
                page=target,
                q=query or None,
                category_id=selected_category or None,
                status=selected_status or None,
            ),
        )

        item_rows = database.execute(
            f"""
            SELECT i.*, c.name AS category_name, {STATUS_SQL}
            FROM items i
            JOIN categories c ON c.id = i.category_id
            {where_sql}
            ORDER BY i.name COLLATE NOCASE
            LIMIT ? OFFSET ?
            """,
            [*params, per_page, (pagination["page"] - 1) * per_page],
        ).fetchall()

        categories = database.execute(
            "SELECT id, name FROM categories ORDER BY name COLLATE NOCASE"
        ).fetchall()

        return render_template(
            "items/list.html",
            item_rows=item_rows,
            categories=categories,
            q=query,
            selected_category=selected_category,
            selected_status=selected_status,
            pagination=pagination,
        )

    @app.route("/items/new", methods=["GET", "POST"])
    @login_required
    def new_item():
        database = db.get_db()
        categories = database.execute(
            "SELECT id, name FROM categories ORDER BY name COLLATE NOCASE"
        ).fetchall()
        item = {
            "code": "",
            "name": "",
            "category_id": "",
            "price": "",
            "stock": "",
            "min_stock": "5",
            "unit": "pcs",
        }
        errors = {}

        if request.method == "POST":
            item, errors = validate_item_form(request.form, categories)
            if not errors:
                duplicate = database.execute(
                    "SELECT 1 FROM items WHERE code = ? COLLATE NOCASE",
                    (item["code"],),
                ).fetchone()
                if duplicate:
                    errors["code"] = "An item with this code already exists."
                else:
                    database.execute(
                        """
                        INSERT INTO items
                            (code, name, category_id, price, stock, min_stock, unit)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            item["code"],
                            item["name"],
                            item["category_id"],
                            item["price"],
                            item["stock"],
                            item["min_stock"],
                            item["unit"],
                        ),
                    )
                    database.commit()
                    flash("Item created successfully.", "success")
                    return redirect(url_for("items"))
            flash("Please fix the highlighted fields.", "error")

        return render_template(
            "items/form.html",
            item=item,
            errors=errors,
            categories=categories,
            is_edit=False,
        )

    @app.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_item(item_id):
        database = db.get_db()
        row = database.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
        if row is None:
            abort(404)

        categories = database.execute(
            "SELECT id, name FROM categories ORDER BY name COLLATE NOCASE"
        ).fetchall()
        item = row
        errors = {}

        if request.method == "POST":
            item, errors = validate_item_form(request.form, categories)
            if not errors:
                duplicate = database.execute(
                    "SELECT 1 FROM items WHERE code = ? COLLATE NOCASE AND id != ?",
                    (item["code"], item_id),
                ).fetchone()
                if duplicate:
                    errors["code"] = "An item with this code already exists."
                else:
                    database.execute(
                        """
                        UPDATE items
                        SET code = ?, name = ?, category_id = ?, price = ?,
                            stock = ?, min_stock = ?, unit = ?,
                            updated_at = datetime('now', 'localtime')
                        WHERE id = ?
                        """,
                        (
                            item["code"],
                            item["name"],
                            item["category_id"],
                            item["price"],
                            item["stock"],
                            item["min_stock"],
                            item["unit"],
                            item_id,
                        ),
                    )
                    database.commit()
                    flash("Item updated successfully.", "success")
                    return redirect(url_for("items"))
            flash("Please fix the highlighted fields.", "error")

        return render_template(
            "items/form.html",
            item=item,
            errors=errors,
            categories=categories,
            is_edit=True,
        )

    @app.post("/items/<int:item_id>/delete")
    @login_required
    def delete_item(item_id):
        database = db.get_db()
        row = database.execute(
            "SELECT name FROM items WHERE id = ?", (item_id,)
        ).fetchone()
        if row is None:
            abort(404)

        database.execute("DELETE FROM items WHERE id = ?", (item_id,))
        database.commit()
        flash(f'Item "{row["name"]}" deleted.', "success")
        return redirect(url_for("items"))

    # --------------------------------------------------------- category routes
    @app.get("/categories")
    @login_required
    def categories():
        rows = db.get_db().execute(
            """
            SELECT c.*, COUNT(i.id) AS item_count
            FROM categories c
            LEFT JOIN items i ON i.category_id = c.id
            GROUP BY c.id
            ORDER BY c.name COLLATE NOCASE
            """
        ).fetchall()
        return render_template("categories/list.html", category_rows=rows)

    @app.route("/categories/new", methods=["GET", "POST"])
    @login_required
    def new_category():
        database = db.get_db()
        category = {"name": "", "description": ""}
        errors = {}

        if request.method == "POST":
            category, errors = validate_category_form(request.form)
            if not errors:
                duplicate = database.execute(
                    "SELECT 1 FROM categories WHERE name = ? COLLATE NOCASE",
                    (category["name"],),
                ).fetchone()
                if duplicate:
                    errors["name"] = "A category with this name already exists."
                else:
                    database.execute(
                        "INSERT INTO categories (name, description) VALUES (?, ?)",
                        (category["name"], category["description"] or None),
                    )
                    database.commit()
                    flash("Category created successfully.", "success")
                    return redirect(url_for("categories"))
            flash("Please fix the highlighted fields.", "error")

        return render_template(
            "categories/form.html",
            category=category,
            errors=errors,
            is_edit=False,
        )

    @app.route("/categories/<int:category_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_category(category_id):
        database = db.get_db()
        row = database.execute(
            "SELECT * FROM categories WHERE id = ?", (category_id,)
        ).fetchone()
        if row is None:
            abort(404)

        category = row
        errors = {}

        if request.method == "POST":
            category, errors = validate_category_form(request.form)
            if not errors:
                duplicate = database.execute(
                    "SELECT 1 FROM categories "
                    "WHERE name = ? COLLATE NOCASE AND id != ?",
                    (category["name"], category_id),
                ).fetchone()
                if duplicate:
                    errors["name"] = "A category with this name already exists."
                else:
                    database.execute(
                        "UPDATE categories SET name = ?, description = ? "
                        "WHERE id = ?",
                        (category["name"], category["description"] or None, category_id),
                    )
                    database.commit()
                    flash("Category updated successfully.", "success")
                    return redirect(url_for("categories"))
            flash("Please fix the highlighted fields.", "error")

        return render_template(
            "categories/form.html",
            category=category,
            errors=errors,
            is_edit=True,
        )

    @app.post("/categories/<int:category_id>/delete")
    @login_required
    def delete_category(category_id):
        database = db.get_db()
        row = database.execute(
            """
            SELECT c.name,
                   (SELECT COUNT(*) FROM items i WHERE i.category_id = c.id)
                       AS item_count
            FROM categories c
            WHERE c.id = ?
            """,
            (category_id,),
        ).fetchone()
        if row is None:
            abort(404)

        if row["item_count"]:
            flash(
                f'Category "{row["name"]}" is still used by '
                f'{row["item_count"]} item(s). Move or delete those items first.',
                "error",
            )
        else:
            database.execute("DELETE FROM categories WHERE id = ?", (category_id,))
            database.commit()
            flash(f'Category "{row["name"]}" deleted.', "success")

        return redirect(url_for("categories"))

    # --------------------------------------------------------- error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(400)
    def bad_request(error):
        description = getattr(error, "description", "Bad request.")
        return render_template("errors/400.html", description=description), 400

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
