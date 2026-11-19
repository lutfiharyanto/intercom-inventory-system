def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_dashboard_shows_statistics(auth):
    response = auth.get("/dashboard")
    assert response.status_code == 200
    assert b"Rp 18.980.000" in response.data
    assert b"Needs attention" in response.data
    assert b"USB-C Headset" in response.data
    assert b"Low stock" in response.data
    assert b"Out of stock" in response.data


def test_dashboard_shows_recent_items(auth):
    response = auth.get("/dashboard")
    assert b"Recently added" in response.data
    assert b"Ergonomic Chair" in response.data


def test_unknown_page_returns_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert b"Page not found" in response.data
