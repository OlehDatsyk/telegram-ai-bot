"""AUTOMATION_API_KEY protects /api/v1/* when it is set."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.api.routes import automation
from app.core.config import get_settings
from app.main import create_app
from app.services.summarize_service import SummarizeService

TEXT = {"text": "A long enough piece of text to summarise for the test."}


@pytest.fixture
def make_client(monkeypatch, fake_ai_client):
    def make(api_key: str) -> TestClient:
        monkeypatch.setenv("AUTOMATION_API_KEY", api_key)
        get_settings.cache_clear()
        app = create_app()
        container = SimpleNamespace(summarize_service=SummarizeService(fake_ai_client))
        app.dependency_overrides[automation._get_container] = lambda: container
        return TestClient(app)

    yield make
    get_settings.cache_clear()


def test_open_when_no_key_is_configured(make_client):
    client = make_client("")
    assert client.post("/api/v1/summarize", json=TEXT).status_code == 200


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong"}, {"X-API-Key": ""}])
def test_rejects_missing_or_wrong_key(make_client, headers):
    client = make_client("s3cret-key")
    response = client.post("/api/v1/summarize", json=TEXT, headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or missing X-API-Key header"}


def test_accepts_the_configured_key(make_client):
    client = make_client("s3cret-key")
    response = client.post("/api/v1/summarize", json=TEXT, headers={"X-API-Key": "s3cret-key"})
    assert response.status_code == 200
    assert response.json()["topic"] == "Fake Topic"


def test_history_is_protected_too(make_client):
    client = make_client("s3cret-key")
    assert client.get("/api/v1/history/42").status_code == 401


def test_health_stays_open(make_client):
    client = make_client("s3cret-key")
    assert client.get("/health").status_code == 200
