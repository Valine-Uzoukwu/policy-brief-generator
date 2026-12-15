"""HTTP API for the Policy Brief Generator."""

from fastapi import FastAPI
from fastapi import HTTPException
import httpx
from .models import Document
from .fetch import fetch_documents

app = FastAPI(title="Policy Brief Generator")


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


  