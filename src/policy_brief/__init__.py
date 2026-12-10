"""Policy Brief Generator: turns Federal Register documents into short, cited briefs."""
from datetime import date

def main() -> None:
    """Entry point for the `policy-brief` command."""
    app_name = "Policy Brief Generator"
    print(f"{app_name}: ready. ({date.today()})")