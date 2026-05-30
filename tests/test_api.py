"""Тесты API на отдельной тестовой БД."""

import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    # Отдельная временная БД на каждый тест-сеанс
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    TestingSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()  # отпускаем файл БД (важно на Windows)
    try:
        os.unlink(path)
    except PermissionError:
        pass


def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_and_stats(client):
    r = client.post("/links", json={"url": "https://example.com/page"})
    assert r.status_code == 201
    code = r.json()["code"]
    assert len(code) == 6

    stats = client.get(f"/links/{code}/stats").json()
    assert stats["original_url"] == "https://example.com/page"
    assert stats["clicks"] == 0


def test_redirect_increments_clicks(client):
    code = client.post("/links", json={"url": "https://example.com/path"}).json()["code"]
    r = client.get(f"/{code}", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == "https://example.com/path"

    stats = client.get(f"/links/{code}/stats").json()
    assert stats["clicks"] == 1


def test_unknown_code_404(client):
    assert client.get("/links/nope12/stats").status_code == 404
    assert client.get("/nope12", follow_redirects=False).status_code == 404


def test_invalid_url_rejected(client):
    assert client.post("/links", json={"url": "not-a-url"}).status_code == 422
