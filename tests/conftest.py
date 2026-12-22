import pytest
from fastapi.testclient import TestClient

from app import config, db
from app.main import app


@pytest.fixture
def new_client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", str(tmp_path / "test.db"))
    db.init_db()

    def build(email=None):
        client = TestClient(app)
        if email:
            client.post("/register", data={"email": email, "password": "motdepasse-de-test"})
        return client

    return build
