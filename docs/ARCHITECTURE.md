# Architecture

## File tree

```
policy-brief-generator/
├── CLAUDE.md              # working rules for building this project with Claude
├── README.md              # what it does, quick start, usage, limitations
├── CHANGELOG.md           # every approved change, newest first
├── LEARNINGS.md           # study notes: concepts, decisions, open questions
├── pyproject.toml         # package metadata, dependencies, `policy-brief` entry point
├── uv.lock                # exact dependency versions, managed by uv
├── .python-version        # Python version uv uses for this project
├── docs/
│   └── ARCHITECTURE.md    # this file
└── src/
    └── policy_brief/
        ├── __init__.py    # main(): the CLI entry point; fetches and prints documents
        ├── fetch.py       # fetch_documents(): calls the Federal Register API
        └── models.py      # Document: pydantic model for one API result
```

## Data flow

So far the pipeline has one stage:

```
policy-brief (CLI) → main() → fetch_documents(limit, term) → Federal Register API
                   → Document.model_validate() → print
```

The planned full pipeline is: fetch → chunk → embed → store → retrieve → generate → cite.

## Components

### CLI entry point: `src/policy_brief/__init__.py`
- `[project.scripts]` in `pyproject.toml` maps the `policy-brief` command to
  `policy_brief:main`, so `uv run policy-brief` calls `main()`.
- `main()` calls `fetch_documents(2, "air")` and prints each result's title and date.
- Depends on: `fetch.py`.

### Fetcher: `src/policy_brief/fetch.py`
- Exists to keep all Federal Register API details (URL, query params, response shape)
  in one place, so later stages get a list of `Document` objects.
- Calls `GET https://www.federalregister.gov/api/v1/documents.json` with:
  - `per_page`: how many results to return
  - `order=newest`: newest documents first
  - `conditions[term]`: full-text search term
  - `fields[]`: only return title, document_number, publication_date and html_url,
    which keeps responses small
- Uses a 10-second timeout so a slow API can't hang the program, and
  `raise_for_status()` so HTTP errors raise an exception instead of failing silently.
- Turns each result into a `Document` with `Document.model_validate()`.
- Depends on: `httpx` (HTTP client) and `models.py`. No API key needed.

### Models: `src/policy_brief/models.py`
- `Document` is a pydantic `BaseModel` with `title`, `document_number`,
  `publication_date` and `html_url`.
- Exists so bad API data fails right where it comes in (`ValidationError`), not
  somewhere later in the code. It also gives typed dot access (`doc.title`).
- `publication_date: date` turns the API's `"YYYY-MM-DD"` string into a real date.
- Its fields must match the `fields[]` list in `fetch.py`. Missing fields fail
  validation, and extra fields are ignored.
- Depends on: `pydantic`.
