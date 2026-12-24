"""Policy Brief Generator: turns Federal Register documents into short, cited briefs."""
from datetime import date

from .fetch import fetch_documents

from .db import connect, create_tables, save_documents




def main() -> None:
    """Fetch the newest documents, print them, and save them to the database."""
    print(f"Policy Brief Generator: ready. ({date.today()})")

    documents = fetch_documents(limit=5, term="housing")

    for doc in documents:
        print(f"{doc.title} ({doc.publication_date})")

     # `with` continues on success, rolls back on error, and always closes the connection.
    with connect() as conn:
        create_tables(conn)
        saved = save_documents(conn, documents)
    print(f"Saved {saved} new documents")



  