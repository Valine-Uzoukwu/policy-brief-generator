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
├── src/
│   └── policy_brief/
│       ├── __init__.py    # main(): the CLI entry point; fetches and prints documents
│       ├── api.py         # FastAPI app: /health and /documents
│       ├── fetch.py       # fetch_documents(): calls the Federal Register API
│       └── models.py      # Document: pydantic model for one API result
└── tests/
    └── test_api.py        # HTTP API tests; fetch_documents is replaced by fakes
```

## Data flow

So far the pipeline has one stage, fetch, with two ways in:

```
policy-brief (CLI) → main() → fetch_documents(limit, term) → Federal Register API
                   → Document.model_validate() → print

GET /documents?limit&term → list_documents() → fetch_documents(limit, term)
                          → Federal Register API → Document.model_validate() → JSON
```

The planned full pipeline is: fetch → chunk → embed → store → retrieve → generate → cite.

## Components

### CLI entry point: `src/policy_brief/__init__.py`
- `[project.scripts]` in `pyproject.toml` maps the `policy-brief` command to
  `policy_brief:main`, so `uv run policy-brief` calls `main()`.
- `main()` calls `fetch_documents(2, "air")` and prints each result's title and date.
- Depends on: `fetch.py`.

### HTTP API: `src/policy_brief/api.py`
- A FastAPI app, so other programs (and later a UI) can get documents as JSON.
- `GET /health` returns `{"status": "ok"}`, a simple check that the service is up.
- `GET /documents` takes `limit: int = 5` and `term: str = ""` as query parameters.
  FastAPI reads them from the URL, converts them using the type hints, and returns
  422 if that fails (for example `?limit=abc`).
- The return type `list[Document]` tells FastAPI to serialize the pydantic models
  to JSON (dates become `"YYYY-MM-DD"`).
- An `httpx.HTTPStatusError` from the fetcher becomes a 502 with a fixed message,
  so clients don't see upstream details. Timeouts and connection errors aren't
  handled yet and return 500.
- Imports `fetch_documents` by name, which is why tests patch `api.fetch_documents`.
- Run it with `uv run fastapi dev src/policy_brief/api.py`.
- Depends on: `fastapi`, `httpx` (for the error type), `fetch.py`, `models.py`.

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

### Tests: `tests/test_api.py`
- Uses FastAPI's `TestClient`, which sends requests into the app in memory (no
  server, no network), much like supertest for Express.
- Uses pytest's `monkeypatch` to swap `api.fetch_documents` for a fake in each test,
  so tests are fast, free and don't depend on live data. The patch is undone after
  each test.
- Covers: `/health`, JSON output, query params reaching the fetcher as the right
  types, 422 on a bad `limit`, and 502 on an upstream HTTP error.
- Not covered: `fetch.py` and `models.py` on their own, and the real API.
- Run with `uv run pytest`.
