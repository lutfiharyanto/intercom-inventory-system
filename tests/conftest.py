import sys
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app
from db import get_db


@pytest.fixture
def app(tmp_path):
    application = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.db"),
            "SECRET_KEY": "test-secret",
            "CSRF_ENABLED": False,
            "SEED": False,
        }
    )

    with application.app_context():
        database = get_db()
        database.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("admin", generate_password_hash("admin123")),
        )
        database.executemany(
            "INSERT INTO categories (name, description) VALUES (?, ?)",
            [
                ("Electronics", "Devices and accessories."),
                ("Office Supplies", "Consumables for the workspace."),
                ("Furniture", "Desks and chairs."),
            ],
        )
        database.executemany(
            """
            INSERT INTO items
                (code, name, category_id, price, stock, min_stock, unit)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("KB-001", "Mechanical Keyboard", 1, 750000, 12, 3, "pcs"),
                ("MS-001", "Wireless Mouse", 1, 250000, 2, 3, "pcs"),
                ("HD-001", "USB-C Headset", 1, 450000, 0, 2, "pcs"),
                ("PN-001", "Gel Pen", 2, 45000, 40, 10, "box"),
                ("NT-001", "A5 Notebook", 2, 35000, 8, 10, "pcs"),
                ("CH-001", "Ergonomic Chair", 3, 1850000, 4, 1, "unit"),
            ],
        )
        database.commit()

    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth(client):
    response = client.post(
        "/login",
        data={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 302
    return client


@pytest.fixture
def insert_item(app):
    def _insert_item(
        code,
        name,
        category_id=1,
        price=1000,
        stock=10,
        min_stock=5,
        unit="pcs",
    ):
        with app.app_context():
            database = get_db()
            database.execute(
                """
                INSERT INTO items
                    (code, name, category_id, price, stock, min_stock, unit)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (code, name, category_id, price, stock, min_stock, unit),
            )
            database.commit()

    return _insert_item
