"""Data shapes used across the app."""

from datetime import date

from pydantic import BaseModel


class Document(BaseModel):
    """A Federal Register document, as returned by the API.

    The fields must match the `fields[]` list in `fetch.py`: a field missing
    from the response fails validation.
    """
    title: str
    document_number: str
    
    # Pydantic turns the API's "YYYY-MM-DD" string into a real date object.
    publication_date: date
    html_url: str
    # Link to the document's full plain text. Optional: not every document has one.
    raw_text_url: str | None = None

class SearchHit(BaseModel):
    """One chunk returned by search, with enough detail to cite it."""

    document_number: str
    chunk_index: int
    content: str
    # Filled in by fusion. Only the order matters, not the size of the number.
    score: float = 0.0
