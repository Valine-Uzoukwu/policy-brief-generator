"""Tests for GET /health."""

from policy_brief import __version__


def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == __version__
    assert body["environment"] == "test"


def test_health_reports_missing_key(client):
    assert client.get("/health").json()["model_configured"] is False
