from db import get_db


def test_categories_require_login(client):
    response = client.get("/categories")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_category_list_shows_counts(auth):
    response = auth.get("/categories")
    assert response.status_code == 200
    assert b"Electronics" in response.data
    assert b"Office Supplies" in response.data
    assert b'<td class="num">3</td>' in response.data


def test_create_category(auth, app):
    response = auth.post(
        "/categories/new",
        data={"name": "Networking", "description": "Routers and switches."},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Category created successfully." in response.data
    assert b"Networking" in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT * FROM categories WHERE name = 'Networking'"
        ).fetchone()
        assert row is not None
        assert row["description"] == "Routers and switches."


def test_create_category_requires_name(auth):
    response = auth.post("/categories/new", data={"name": "", "description": ""})
    assert response.status_code == 200
    assert b"Name is required." in response.data


def test_create_category_rejects_duplicate_name_case_insensitive(auth):
    response = auth.post(
        "/categories/new",
        data={"name": "electronics", "description": ""},
    )
    assert response.status_code == 200
    assert b"A category with this name already exists." in response.data


def test_edit_category(auth, app):
    with app.app_context():
        category_id = get_db().execute(
            "SELECT id FROM categories WHERE name = 'Office Supplies'"
        ).fetchone()["id"]

    response = auth.get(f"/categories/{category_id}/edit")
    assert response.status_code == 200
    assert b"Office Supplies" in response.data

    response = auth.post(
        f"/categories/{category_id}/edit",
        data={"name": "Office", "description": "Updated description."},
        follow_redirects=True,
    )
    assert b"Category updated successfully." in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT * FROM categories WHERE id = ?", (category_id,)
        ).fetchone()
        assert row["name"] == "Office"
        assert row["description"] == "Updated description."


def test_delete_used_category_is_rejected(auth, app):
    with app.app_context():
        category_id = get_db().execute(
            "SELECT id FROM categories WHERE name = 'Electronics'"
        ).fetchone()["id"]

    response = auth.post(
        f"/categories/{category_id}/delete", follow_redirects=True
    )
    assert b"is still used by 3 item(s)" in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT id FROM categories WHERE id = ?", (category_id,)
        ).fetchone()
        assert row is not None


def test_delete_empty_category(auth, app):
    with app.app_context():
        database = get_db()
        cursor = database.execute(
            "INSERT INTO categories (name, description) VALUES (?, ?)",
            ("Temporary", "To be removed."),
        )
        category_id = cursor.lastrowid
        database.commit()

    response = auth.post(
        f"/categories/{category_id}/delete", follow_redirects=True
    )
    assert b"Temporary" in response.data
    assert b"deleted." in response.data

    with app.app_context():
        row = get_db().execute(
            "SELECT id FROM categories WHERE id = ?", (category_id,)
        ).fetchone()
        assert row is None


def test_missing_category_returns_404(auth):
    assert auth.get("/categories/9999/edit").status_code == 404
    assert auth.post("/categories/9999/delete").status_code == 404
