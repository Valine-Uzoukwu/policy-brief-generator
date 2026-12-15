"""Tests for the HTTP API. They never call the real Federal Register API.

How these tests work:
- TestClient (like supertest in Node) sends requests straight into the FastAPI app
  in memory. No server starts and no network is used.
- Tests that reach fetch_documents replace it with a fake via monkeypatch.
  We patch api.fetch_documents, not policy_brief.fetch.fetch_documents, because
  `from .fetch import fetch_documents` copied the name into api's namespace, and the
  route looks it up there. Patch where a name is used, not where it's defined.
  monkeypatch undoes the change after each test.
"""

from datetime import date

import httpx
from fastapi.testclient import TestClient

from policy_brief import api
from policy_brief.api import app
from policy_brief.models import Document

# One client for the whole module. The app has no startup/shutdown events yet,
# so it doesn't need `with TestClient(app) as client:`.
client = TestClient(app)


# One fake document, shaped like a real Federal Register result.
FAKE_DOCS = [
    Document(
        document_number="2026-00001",
        title="Fair Housing Rule",
        publication_date=date(2026, 12, 10),
        html_url="https://www.federalregister.gov/d/2026-00001",
    ),
]


def test_health_returns_ok() -> None:
    """GET /health answers 200 with status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_documents_returns_fake_docs_as_json(monkeypatch) -> None:
    """GET /documents returns whatever fetch_documents gives it, as JSON."""

    def fake_fetch(limit: int = 5, term: str = "") -> list[Document]:
        return FAKE_DOCS

    monkeypatch.setattr(api, "fetch_documents", fake_fetch)

    response = client.get("/documents")
    assert response.status_code == 200
    assert response.json()[0]["title"] == "Fair Housing Rule"
    # FastAPI serializes the date object to an ISO string in the JSON.
    assert response.json()[0]["publication_date"] == "2026-12-10"


def test_documents_passes_query_params_through(monkeypatch) -> None:
    """?limit=3&term=housing reaches fetch_documents unchanged."""
    calls = []  # the fake records its arguments here, like vi.fn().mock.calls

    def fake_fetch(limit: int = 5, term: str = "") -> list[Document]:
        # append() returns None, so `None or []` returns the empty list.
        return calls.append((limit, term)) or []

    monkeypatch.setattr(api, "fetch_documents", fake_fetch)

    response = client.get("/documents?limit=3&term=housing")
    assert response.status_code == 200
    # limit is the int 3, not the string "3": FastAPI converted it using the
    # `limit: int` type hint on the route.
    assert calls == [(3, "housing")]


def test_documents_rejects_non_number_limit() -> None:
    """?limit=abc fails validation with 422 before our code runs."""
    # No patch needed: FastAPI rejects the request before list_documents is
    # called, so fetch_documents (and the real API) is never reached.
    response = client.get("/documents?limit=abc")
    assert response.status_code == 422


def test_documents_returns_502_when_upstream_fails(monkeypatch) -> None:
    """A Federal Register error becomes a 502 with a safe message."""

    def failing_fetch(limit: int = 5, term: str = "") -> list[Document]:
        # Build the same error raise_for_status() raises on a 503, so the route's
        # `except httpx.HTTPStatusError` branch runs.
        request = httpx.Request("GET", "https://www.federalregister.gov/api/v1/documents.json")
        raise httpx.HTTPStatusError(
            "Service Unavailable", request=request, response=httpx.Response(503, request=request)
        )

    monkeypatch.setattr(api, "fetch_documents", failing_fetch)

    response = client.get("/documents")
    # 502 Bad Gateway: our service is fine, but the service behind it failed.
    assert response.status_code == 502
    # The client sees a fixed message, not the upstream error's details.
    assert response.json()["detail"] == "Federal Register API unavailable"
