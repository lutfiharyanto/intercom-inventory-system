from db import get_db

ITEM_PAYLOAD = {
    "code": "NEW-001",
    "name": "USB Hub",
    "category_id": "1",
    "price": "99000",
    "stock": "7",
    "min_stock": "2",
    "unit": "pcs",
}


def get_item_id(app, code):
    with app.app_context():
        return get_db().execute(
            "SELECT id FROM items WHERE code = ?", (code,)
        ).fetchone()["id"]


def test_items_require_login(client):
    response = client.get("/items")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_item_list_shows_data(auth):
    response = auth.get("/items")
    assert response.status_code == 200
    assert b"Mechanical Keyboard" in response.data
    assert b"Rp 750.000" in response.data
    assert b"In stock" in response.data
    assert b"Low stock" in response.data
    assert b"Out of stock" in response.data


def test_search_filters_by_name(auth):
    response = auth.get("/items?q=keyboard")
    assert b"Mechanical Keyboard" in response.data
    assert b"Wireless Mouse" not in response.data


def test_search_filters_by_code(auth):
    response = auth.get("/items?q=MS-001")
    assert b"Wireless Mouse" in response.data
    assert b"Mechanical Keyboard" not in response.data


def test_filter_by_category(auth, app):
    with app.app_context():
        office_id = get_db().execute(
            "SELECT id FROM categories WHERE name = 'Office Supplies'"
        ).fetchone()["id"]

    response = auth.get(f"/items?category_id={office_id}")
    assert b"Gel Pen" in response.data
    assert b"Mechanical Keyboard" not in response.data


def test_filter_by_stock_status(auth):
    response = auth.get("/items?status=out")
    assert b"USB-C Headset" in response.data
    assert b"Mechanical Keyboard" not in response.data

    response = auth.get("/items?status=low")
    assert b"Wireless Mouse" in response.data
    assert b"A5 Notebook" in response.data
    assert b"Mechanical Keyboard" not in response.data


def test_pagination(auth, insert_item):
    for index in range(12):
        insert_item(code=f"TST-{index:03d}", name=f"Test Item {index:03d}")

    response = auth.get("/items")
    assert b"Showing 1" in response.data
    assert b"of 18" in response.data

    response = auth.get("/items?page=2")
    assert response.status_code == 200
    assert b"Showing 11" in response.data
    assert b"of 18" in response.data


def test_create_item(auth, app):
    response = auth.post("/items/new", data=ITEM_PAYLOAD, follow_redirects=True)
    assert response.status_code == 200
    assert b"Item created successfully." in response.data
    assert b"USB Hub" in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT * FROM items WHERE code = 'NEW-001'"
        ).fetchone()
        assert row is not None
        assert row["price"] == 99000
        assert row["stock"] == 7
        assert row["min_stock"] == 2


def test_create_item_uppercases_code(auth, app):
    payload = dict(ITEM_PAYLOAD, code="lower-002")
    auth.post("/items/new", data=payload)

    with app.app_context():
        row = get_db().execute(
            "SELECT code FROM items WHERE code = 'LOWER-002'"
        ).fetchone()
        assert row is not None


def test_create_item_rejects_duplicate_code(auth):
    payload = dict(ITEM_PAYLOAD, code="kb-001")
    response = auth.post("/items/new", data=payload)
    assert response.status_code == 200
    assert b"An item with this code already exists." in response.data


def test_create_item_validates_required_name(auth):
    payload = dict(ITEM_PAYLOAD, name="")
    response = auth.post("/items/new", data=payload)
    assert response.status_code == 200
    assert b"Name is required." in response.data


def test_create_item_rejects_negative_price(auth):
    payload = dict(ITEM_PAYLOAD, price="-5")
    response = auth.post("/items/new", data=payload)
    assert response.status_code == 200
    assert b"Enter a valid price of 0 or greater." in response.data


def test_create_item_rejects_non_integer_stock(auth):
    payload = dict(ITEM_PAYLOAD, stock="1.5")
    response = auth.post("/items/new", data=payload)
    assert response.status_code == 200
    assert b"Enter a whole number of 0 or greater." in response.data


def test_create_item_rejects_unknown_category(auth):
    payload = dict(ITEM_PAYLOAD, category_id="999")
    response = auth.post("/items/new", data=payload)
    assert response.status_code == 200
    assert b"Select a valid category." in response.data


def test_edit_item(auth, app):
    item_id = get_item_id(app, "KB-001")

    response = auth.get(f"/items/{item_id}/edit")
    assert response.status_code == 200
    assert b"Mechanical Keyboard" in response.data

    payload = dict(ITEM_PAYLOAD, code="KB-001", name="Mechanical Keyboard Pro", stock="20")
    response = auth.post(
        f"/items/{item_id}/edit", data=payload, follow_redirects=True
    )
    assert b"Item updated successfully." in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
        assert row["name"] == "Mechanical Keyboard Pro"
        assert row["stock"] == 20


def test_edit_item_keeps_current_code(auth, app):
    item_id = get_item_id(app, "KB-001")
    payload = dict(
        ITEM_PAYLOAD,
        code="KB-001",
        name="Mechanical Keyboard",
        price="750000",
        stock="12",
        min_stock="3",
    )
    response = auth.post(
        f"/items/{item_id}/edit", data=payload, follow_redirects=True
    )
    assert b"Item updated successfully." in response.data


def test_edit_missing_item_returns_404(auth):
    assert auth.get("/items/9999/edit").status_code == 404
    assert auth.post("/items/9999/delete").status_code == 404


def test_delete_item(auth, app):
    item_id = get_item_id(app, "HD-001")
    response = auth.post(f"/items/{item_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"deleted" in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT id FROM items WHERE id = ?", (item_id,)
        ).fetchone()
        assert row is None
