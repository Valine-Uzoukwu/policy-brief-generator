"""Integration tests for db.py. They need the Docker database running."""

import os
from datetime import date

import numpy as np
import pytest

from policy_brief.db import connect, create_tables, has_chunks, save_chunks, save_documents
from policy_brief.models import Document

pytestmark = pytest.mark.skipif("DATABASE_URL" not in os.environ, reason="needs DATABASE_URL")

DOC = Document(
    document_number="2026-00001",
    title="Fair Housing Rule",
    publication_date=date(2026, 12, 10),
    html_url="https://www.federalregister.gov/d/2026-00001",
)


def reset(conn) -> None:
    """Empty both tables. Chunks first, because they reference documents."""
    create_tables(conn)
    conn.execute("DELETE FROM chunks")
    conn.execute("DELETE FROM documents")


def test_save_documents_skips_duplicates() -> None:
    with connect() as conn:
        reset(conn)
        assert save_documents(conn, [DOC]) == 1
        assert save_documents(conn, [DOC]) == 0


def test_save_chunks_skips_duplicates() -> None:
    """Fake vectors stand in for the model, so this test needs no download."""
    fake_vectors = np.full((2, 384), 0.05)
    with connect() as conn:
        reset(conn)
        save_documents(conn, [DOC])
        assert not has_chunks(conn, DOC.document_number)
        assert save_chunks(conn, DOC.document_number, ["one", "two"], fake_vectors) == 2
        assert save_chunks(conn, DOC.document_number, ["one", "two"], fake_vectors) == 0
        assert has_chunks(conn, DOC.document_number)