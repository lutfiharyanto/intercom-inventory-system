"""SQLite helpers and seed data for the inventory application."""

import os
import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent

SEED_CATEGORIES = [
    ("Electronics", "Keyboards, mice, headsets, and other devices."),
    ("Office Supplies", "Everyday consumables for the workspace."),
    ("Furniture", "Desks, chairs, and other office furniture."),
]

SEED_ITEMS = [
    ("KB-001", "Mechanical Keyboard", "Electronics", 750000, 12, 3, "pcs"),
    ("MS-001", "Wireless Mouse", "Electronics", 250000, 2, 3, "pcs"),
    ("HD-001", "USB-C Headset", "Electronics", 450000, 0, 2, "pcs"),
    ("PN-001", "Gel Pen (Box of 12)", "Office Supplies", 45000, 40, 10, "box"),
    ("NT-001", "A5 Notebook", "Office Supplies", 35000, 8, 10, "pcs"),
    ("CH-001", "Ergonomic Chair", "Furniture", 1850000, 4, 1, "unit"),
    ("DS-001", "Standing Desk", "Furniture", 2750000, 1, 1, "unit"),
    ("LP-001", "Desk Lamp", "Furniture", 320000, 15, 5, "pcs"),
]


def get_db():
    """Return a request-scoped database connection."""
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    """Close the database connection at the end of the request."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    """Create the database schema if it does not exist yet."""
    schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
    database = get_db()
    database.executescript(schema)
    database.commit()


def seed_db(fresh=True):
    """Create the admin account and, on first run, sample inventory data.

    Seeding is idempotent: the admin account is only created when no user
    exists, and sample categories/items are only inserted for a brand new
    database.
    """
    database = get_db()

    if database.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        username = os.environ.get("ADMIN_USERNAME", "admin")
        password = os.environ.get("ADMIN_PASSWORD", "admin123")
        database.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password)),
        )

    if fresh:
        database.executemany(
            "INSERT OR IGNORE INTO categories (name, description) VALUES (?, ?)",
            SEED_CATEGORIES,
        )
        category_ids = {
            row["name"]: row["id"]
            for row in database.execute("SELECT id, name FROM categories")
        }
        for code, name, category_name, price, stock, min_stock, unit in SEED_ITEMS:
            category_id = category_ids.get(category_name)
            if category_id is None:
                continue
            database.execute(
                """
                INSERT OR IGNORE INTO items
                    (code, name, category_id, price, stock, min_stock, unit)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (code, name, category_id, price, stock, min_stock, unit),
            )

    database.commit()


@click.command("init-db")
def init_db_command():
    """Create the database tables."""
    init_db()
    click.echo("Initialized the database.")


@click.command("seed-db")
def seed_db_command():
    """Insert the admin account and sample data if missing."""
    seed_db(fresh=True)
    click.echo("Seeded the database.")


def init_app(app):
    """Register database lifecycle hooks and CLI commands."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
