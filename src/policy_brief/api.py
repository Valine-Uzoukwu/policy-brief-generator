"""HTTP API for the Policy Brief Generator."""
from collections.abc import Iterator

import httpx
import psycopg
from fastapi import Depends, FastAPI, HTTPException, Query

from .db import connect
from .fetch import fetch_documents
from .models import Document, SearchHit
from .search import hybrid_search

app = FastAPI(title="Policy Brief Generator")
#/docs pulls give swagger docs 

@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service is running."""
    return {"status": "ok"}



@app.get("/documents")
def list_documents(limit: int = 5, term: str = "") -> list[Document]:
    """Return the newest Federal Register documents, optionally filtered.

    Query parameters:
        limit: how many documents to return (default 5).
        term: optional search word, e.g. "housing".

    Returns:
        A JSON list of documents: number, title, date and URL.
    """

    try:
        return fetch_documents(limit=limit, term=term)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail="Federal Register API unavailable") from e 

def get_conn() -> Iterator[psycopg.Connection]:
    """Give a route one database connection, and close it when the request ends.

    FastAPI runs the code before `yield` before the route, and the rest after it.
    Tests swap this out with app.dependency_overrides, so they need no database.
    """
    with connect() as conn:
        yield conn


@app.get("/search")
def search(
    q: str = Query(min_length=1),
    limit: int = Query(default=5, ge=1, le=20),
    conn: psycopg.Connection = Depends(get_conn),
) -> list[SearchHit]:
    """Return the chunks that best match a question, by meaning and by keyword.

    Query parameters:
        q: the question or search words (required).
        limit: how many chunks to return, 1 to 20 (default 5).
    """
    return hybrid_search(conn, q, limit)
  