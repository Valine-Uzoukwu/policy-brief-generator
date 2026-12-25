"""Fetch documents from the Federal Register API."""
import httpx
from .models import Document
import html
import re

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
        "fields[]": ["title", "document_number", "raw_text_url", "publication_date", "html_url" ],
    }
    # A timeout stops the program hanging forever if the API is slow.
    response = httpx.get(API_URL, params=params, timeout=10.0)
    response.raise_for_status()

    # Validate here, at the boundary, so bad API data fails before the rest of the app uses it.
    data = response.json()["results"]
    return [Document.model_validate(doc) for doc in data]



def fetch_text(url: str) -> str:
    """Download a document's full text.

    Raises:
        httpx.HTTPStatusError: if the download fails.
    """
    # Full texts are big, so allow longer than the search call's 10 seconds.
    response = httpx.get(url, timeout=30.0, follow_redirects=True)
    response.raise_for_status()
    # The raw-text page may wrap the text in a little HTML, like <pre>. Strip any tags,
    # then turn entities like &amp; back into characters.
    return html.unescape(re.sub(r"<[^>]+>", "", response.text))
