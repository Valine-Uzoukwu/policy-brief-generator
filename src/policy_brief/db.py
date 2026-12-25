"""Store Federal Register documents and their embedded chunks in Postgres."""

import os

import numpy as np
import psycopg
from pgvector.psycopg import register_vector

from .models import Document, SearchHit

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
    # Postgres keeps this column in sync with `content` by itself. It holds the
    # chunk's words in a searchable form: lowercased, stemmed, stop words removed.
    conn.execute(
        """
        ALTER TABLE chunks ADD COLUMN IF NOT EXISTS search_text TSVECTOR
            GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
        """
    )
    # Indexes keep both searches fast as the table grows. Without them, every
    # search reads every row.
    conn.execute("CREATE INDEX IF NOT EXISTS chunks_search_text_idx ON chunks USING GIN (search_text)")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops)"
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

def semantic_search(conn: psycopg.Connection, query_vector: np.ndarray, limit: int) -> list[SearchHit]:
    """Return the chunks whose embeddings are closest in meaning to the query, closest first.

    Args:
        conn: an open connection.
        query_vector: the embedded query, the same width as the stored vectors.
        limit: how many chunks to return.
    """
    register_vector(conn)
    # <=> is pgvector's cosine distance: 0 means same direction, so smallest first.
    rows = conn.execute(
        """
        SELECT document_number, chunk_index, content
        FROM chunks
        ORDER BY embedding <=> %s
        LIMIT %s
        """,
        (query_vector, limit),
    ).fetchall()
    return [SearchHit(document_number=d, chunk_index=i, content=c) for d, i, c in rows]


def keyword_search(conn: psycopg.Connection, query: str, limit: int) -> list[SearchHit]:
    """Return the chunks that contain the query's words, best match first.

    Args:
        conn: an open connection.
        query: search words. Quotes, OR and -word work as on a search engine.
        limit: how many chunks to return.
    """
    # websearch_to_tsquery never raises on odd user input, unlike to_tsquery.
   # @@ means "matches": does this chunk's word list contain the query's words?
    rows = conn.execute(
        """
        SELECT document_number, chunk_index, content
        FROM chunks, websearch_to_tsquery('english', %s) AS query
        WHERE search_text @@ query
        ORDER BY ts_rank(search_text, query) DESC
        LIMIT %s
        """,
        (query, limit),
    ).fetchall()
    return [SearchHit(document_number=d, chunk_index=i, content=c) for d, i, c in rows]
