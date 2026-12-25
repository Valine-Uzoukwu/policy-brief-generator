"""Integration tests for search against the Docker database. Fake vectors, no model."""

import os
from datetime import date

import numpy as np
import pytest

from policy_brief import search
from policy_brief.db import (
    connect,
    create_tables,
    keyword_search,
    save_chunks,
    save_documents,
    semantic_search,
)
from policy_brief.models import Document

pytestmark = pytest.mark.skipif("DATABASE_URL" not in os.environ, reason="needs DATABASE_URL")

DOC = Document(
    document_number="2026-00002",
    title="Rental Assistance Update",
    publication_date=date(2026, 12, 11),
    html_url="https://www.federalregister.gov/d/2026-00002",
)
CHUNKS = [
    "Landlords must give 30 days notice before an eviction.",
    "Grants fund weatherization of older homes.",
    "Tenants may appeal a housing voucher decision.",
]


def axis(i: int) -> np.ndarray:
    """A unit vector pointing along dimension i. Each fake chunk gets its own direction."""
    v = np.zeros(384)
    v[i] = 1.0
    return v


@pytest.fixture
def conn():
    """A connection to a database holding one document and three fake-embedded chunks."""
    with connect() as conn:
        create_tables(conn)
        conn.execute("DELETE FROM chunks")
        conn.execute("DELETE FROM documents")
        save_documents(conn, [DOC])
        save_chunks(conn, DOC.document_number, CHUNKS, np.stack([axis(0), axis(1), axis(2)]))
        yield conn


def test_semantic_search_returns_closest_vector_first(conn) -> None:
    # Mostly dimension 1, a little dimension 0: chunk 1 closest, then chunk 0.
    query = 0.9 * axis(1) + 0.1 * axis(0)
    hits = semantic_search(conn, query, limit=2)
    assert [h.chunk_index for h in hits] == [1, 0]


def test_keyword_search_matches_word_stems(conn) -> None:
    # "evictions" matches "eviction": both are stemmed to the same word.
    hits = keyword_search(conn, "evictions", limit=5)
    assert [h.chunk_index for h in hits] == [0]


def test_keyword_search_ignores_odd_input(conn) -> None:
    assert keyword_search(conn, '"unclosed quote & | !', limit=5) == []


def test_hybrid_search_puts_chunk_found_by_both_first(conn, monkeypatch) -> None:
    # The fake query vector points at chunk 2, and the keyword "voucher" is only
    # in chunk 2, so both searches agree.
    monkeypatch.setattr(search, "embed_query", lambda q: axis(2))
    hits = search.hybrid_search(conn, "voucher", limit=3)
    assert hits[0].chunk_index == 2
    assert len(hits) == 3