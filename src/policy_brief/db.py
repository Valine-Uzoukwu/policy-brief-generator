"""Store Federal Register documents in Postgres."""

import os
import psycopg
from .models import Document

def connect() -> psycopg.Connection:
    """Open a connection to the database in DATABASE_URL.

    The caller owns the connection and should close it, e.g. `with connect() as conn:`.

    Raises:
        KeyError: if DATABASE_URL is not set (run with --env-file .env).
        psycopg.OperationalError: if the database isn't reachable.
    """
    # Read the URL at call time, not import time, so tests and --env-file both work.
    return psycopg.connect(os.environ["DATABASE_URL"])



def create_tables(conn: psycopg.Connection) -> None:
    """Create the documents table if it doesn't exist yet. Safe to run every time."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS documents (
            document_number TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            publication_date DATE NOT NULL,
            html_url TEXT NOT NULL
        )
        """
        
    )
    

def save_documents(conn: psycopg.Connection, documents: list[Document]) -> int:
    """Insert documents, skipping any already stored.

    Args:
        conn: an open connection.
        documents: the documents to store.

    Returns:
        How many new rows were inserted (0 if all were already there).
    """
    saved = 0
    with conn.cursor() as cur:
        for doc in documents:
            
            cur.execute(
                """
                INSERT INTO documents (document_number, title, publication_date, html_url)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (document_number) DO NOTHING
                """,
                (doc.document_number, doc.title, doc.publication_date, doc.html_url),
            )
            saved += cur.rowcount
    return saved