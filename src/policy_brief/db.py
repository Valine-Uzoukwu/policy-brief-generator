"""Store Federal Register documents and their embedded chunks in Postgres."""

import os

import numpy as np
import psycopg
from pgvector.psycopg import register_vector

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
    """Create the documents and chunks tables if they don't exist. Safe to run every time."""
    # The `vector` column type comes from the pgvector extension.
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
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
    # 384 must match the size of the vectors embed() returns.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            document_number TEXT NOT NULL REFERENCES documents (document_number),
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            embedding VECTOR(384) NOT NULL,
            PRIMARY KEY (document_number, chunk_index)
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


def has_chunks(conn: psycopg.Connection, document_number: str) -> bool:
    """Return True if this document already has chunks stored."""
    row = conn.execute(
        "SELECT 1 FROM chunks WHERE document_number = %s LIMIT 1", (document_number,)
    ).fetchone()
    return row is not None


def save_chunks(
    conn: psycopg.Connection, document_number: str, chunks: list[str], embeddings: np.ndarray
) -> int:
    """Insert a document's chunks and vectors, skipping any already stored.

    Args:
        conn: an open connection. create_tables must have run on this database.
        document_number: the document the chunks came from. It must already be saved.
        chunks: the chunk texts, in document order.
        embeddings: one vector per chunk, in the same order.

    Returns:
        How many new rows were inserted.

    Raises:
        ValueError: if there isn't exactly one vector per chunk.
        psycopg.errors.ForeignKeyViolation: if the document hasn't been saved.
    """
    # Teaches this connection to send numpy arrays as pgvector values.
    register_vector(conn)
    saved = 0
    with conn.cursor() as cur:
        # strict=True raises on a length mismatch instead of silently dropping chunks.
        for index, (content, embedding) in enumerate(zip(chunks, embeddings, strict=True)):
            cur.execute(
                """
                INSERT INTO chunks (document_number, chunk_index, content, embedding)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (document_number, chunk_index) DO NOTHING
                """,
                (document_number, index, content, embedding),
            )
            saved += cur.rowcount
    return saved
