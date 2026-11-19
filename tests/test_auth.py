def test_root_redirects_to_login(client):
    response = client.get("/")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login?next=" in response.headers["Location"]


def test_login_rejects_invalid_credentials(client):
    response = client.post(
        "/login",
        data={"username": "admin", "password": "wrong-password"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Invalid username or password." in response.data
    assert client.get("/dashboard").status_code == 302


def test_login_accepts_valid_credentials(client):
    response = client.post(
        "/login",
        data={"username": "admin", "password": "admin123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Dashboard" in response.data
    assert b"Needs attention" in response.data


def test_login_redirects_to_safe_next_page(client):
    response = client.post(
        "/login?next=/categories",
        data={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/categories"


def test_login_ignores_external_next_page(client):
    response = client.post(
        "/login?next=//evil.example/phish",
        data={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/dashboard"


def test_logout_clears_session(auth):
    response = auth.post("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Sign in" in response.data
    assert auth.get("/dashboard").status_code == 302


def test_csrf_is_required_for_posts(app):
    app.config["CSRF_ENABLED"] = True
    with app.test_client() as client:
        client.get("/login")

        response = client.post(
            "/login",
            data={"username": "admin", "password": "admin123"},
        )
        assert response.status_code == 400
        assert b"security token is invalid" in response.data

        with client.session_transaction() as session:
            token = session["csrf_token"]

        response = client.post(
            "/login",
            data={
                "username": "admin",
                "password": "admin123",
                "csrf_token": token,
            },
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert b"Dashboard" in response.data
