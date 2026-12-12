"""Fetch documents from the Federal Register API."""
import httpx
from .models import Document

API_URL = "https://www.federalregister.gov/api/v1/documents.json"


def fetch_documents(limit: int = 5, term: str = "") -> list[Document]:
    """Return the newest Federal Register documents as typed objects.

    Args:
        limit: how many documents to return.
        term: search word to filter by; empty means no filter.

    Returns:
        A list of Document objects, newest first.

    Raises:
        httpx.HTTPStatusError: if the API returns an error status.
        pydantic.ValidationError: if a result is missing a field or has the wrong type.
    """
    params = {
        "per_page": limit,
        "order": "newest",
        "conditions[term]": term,
        # Must match the fields on Document, or validation fails below.
        "fields[]": ["title", "document_number", "publication_date", "html_url" ],
    }
    # A timeout stops the program hanging forever if the API is slow.
    response = httpx.get(API_URL, params=params, timeout=10.0)
    response.raise_for_status()

    # Validate here, at the boundary, so bad API data fails before the rest of the app uses it.
    data = response.json()["results"]
    return [Document.model_validate(doc) for doc in data]
