"""Integration tests for db.py. They need the Docker database running."""

import os
from datetime import date

import pytest

from policy_brief.db import connect, create_tables, save_documents
from policy_brief.models import Document

# Skip every test in this file when there's no database configured.
pytestmark = pytest.mark.skipif("DATABASE_URL" not in os.environ, reason="needs DATABASE_URL")

DOC = Document(
    document_number="2026-00001",
    title="Fair Housing Rule",
    publication_date=date(2026, 12, 10),
    html_url="https://www.federalregister.gov/d/2026-00001",
)


def test_save_documents_skips_duplicates() -> None:
    """Saving the same document twice stores it once."""
    with connect() as conn:
        create_tables(conn)
        conn.execute("DELETE FROM documents")  # start clean
        assert save_documents(conn, [DOC]) == 1
        assert save_documents(conn, [DOC]) == 0
        assert conn.execute("SELECT count(*) FROM documents").fetchone()[0] == 1