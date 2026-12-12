"""Policy Brief Generator: turns Federal Register documents into short, cited briefs."""
from datetime import date

from policy_brief import fetch


def main() -> None:
    """Entry point for the `policy-brief` command."""
    app_name = "Policy Brief Generator"
    print(f"{app_name}: ready. ({date.today()})")
    print("Fetching the latest Federal Register documents...:")
    documents = fetch.fetch_documents(2,"air")
    for doc in documents:
        print(f"{doc.title} ({doc.publication_date})")