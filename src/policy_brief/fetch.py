"""Fetch documents from the Federal Register API."""
import httpx
from .models import Document

API_URL = "https://www.federalregister.gov/api/v1/documents.json"


def fetch_documents(limit: int = 5, term: str = "") -> list[dict]:
    """Return the newest Federal Register documents.

    Args:
        limit: how many documents to return.
        term: the search term to filter documents by.

    Returns:
        A list of document dicts, each with a title, number, date and URL.

    Raises:
        httpx.HTTPStatusError: if the API returns an error status.
    """
    params = {
        "per_page": limit,
        "order": "newest",
        "conditions[term]": term,
        "fields[]": ["title", "document_number", "publication_date", "html_url" ],
    }
    # A timeout stops the program hanging forever if the API is slow.
    response = httpx.get(API_URL, params=params, timeout=10.0)
    response.raise_for_status()
    #  Turn each dict in response.json()["results"] into a Document

    data = response.json()["results"]
    return [Document.model_validate(doc) for doc in data]
    # return 