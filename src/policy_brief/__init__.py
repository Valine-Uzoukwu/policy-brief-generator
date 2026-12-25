"""Policy Brief Generator: turns Federal Register documents into short, cited briefs."""
from datetime import date

from .chunk import chunk_text
from .db import connect, create_tables, has_chunks, save_chunks, save_documents
from .embed import embed
from .fetch import fetch_documents, fetch_text


def main() -> None:
    """Fetch the newest housing documents, save them, then chunk and embed their text.

    Raises:
        httpx.HTTPStatusError: if a Federal Register request returns an error status.
        pydantic.ValidationError: if the API returns data in an unexpected shape.
        KeyError: if DATABASE_URL is not set.
        psycopg.OperationalError: if the database isn't reachable.
    """
    print(f"Policy Brief Generator: ready. ({date.today()})")

    # Small limit and one topic keep runs quick while the pipeline is being built.
    documents = fetch_documents(limit=5, term="housing")

    for doc in documents:
        print(f"{doc.title} ({doc.publication_date})")

    # `with` commits on success, rolls back on error, and always closes the connection.
    with connect() as conn:
        create_tables(conn)
        # Documents already stored are skipped, so running this again is safe.
        saved = save_documents(conn, documents)
        # Commit now, so a failed download below can't undo the saved documents.
        conn.commit()
        # Can be fewer than were fetched, because only new rows are counted.
        print(f"Saved {saved} new documents")

        for doc in documents:
            # Embedding costs time, so skip documents with no text or already done.
            if doc.raw_text_url is None or has_chunks(conn, doc.document_number):
                continue
            # Full documents are too long to search precisely, so embed smaller chunks.
            chunks = chunk_text(fetch_text(doc.raw_text_url))
            saved = save_chunks(conn, doc.document_number, chunks, embed(chunks))
            # Commit per document, so a later failure keeps the work done so far.
            conn.commit()
            # Cut the title so each document stays on one line.
            print(f"{doc.document_number}: {saved} chunks  {doc.title[:60]}")
