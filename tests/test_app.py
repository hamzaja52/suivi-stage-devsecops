def add(client, company="Exemple SA", position="Stage DevOps", **extra):
    return client.post("/applications", data={"company": company, "position": position, **extra})


def test_health(new_client):
    assert new_client().get("/health").json() == {"status": "ok"}


def test_home_requires_login(new_client):
    response = new_client().get("/", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_login_with_wrong_password_is_refused(new_client):
    new_client("a@example.com")
    response = new_client().post("/login", data={"email": "a@example.com", "password": "faux"})
    assert response.status_code == 401


def test_login_then_logout(new_client):
    new_client("a@example.com")
    client = new_client()
    client.post("/login", data={"email": "a@example.com", "password": "motdepasse-de-test"})
    assert "Mes candidatures" in client.get("/").text
    client.post("/logout")
    assert client.get("/", follow_redirects=False).status_code == 303


def test_add_search_and_delete(new_client):
    client = new_client("a@example.com")
    add(client, company="Alpha")
    add(client, company="Beta")
    page = client.get("/", params={"q": "Alp"}).text
    assert "Alpha" in page and "Beta" not in page
    client.post("/applications/1/delete")
    assert "Alpha" not in client.get("/").text


def test_detail_shows_notes(new_client):
    client = new_client("a@example.com")
    add(client, notes="Relancer lundi")
    assert "Relancer lundi" in client.get("/applications/1").text


def test_unknown_status_is_refused(new_client):
    assert add(new_client("a@example.com"), status="inconnu").status_code == 400
