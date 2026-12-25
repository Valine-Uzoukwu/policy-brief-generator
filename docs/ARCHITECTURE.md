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
├── compose.yaml           # local Postgres with pgvector
├── .python-version        # Python version uv uses for this project
├── docs/
│   └── ARCHITECTURE.md    # this file
├── src/
│   └── policy_brief/
│       ├── __init__.py    # main(): the CLI entry point; runs fetch → chunk → embed → store
│       ├── api.py         # FastAPI app: /health and /documents
│       ├── chunk.py       # chunk_text(): splits text into chunks of up to 1000 characters
│       ├── db.py          # Postgres tables, and saving documents and chunks
│       ├── embed.py       # embed(): turns chunks into vectors with a local model
│       ├── fetch.py       # fetch_documents() and fetch_text(): Federal Register calls
│       └── models.py      # Document: pydantic model for one API result
└── tests/
    ├── test_api.py        # HTTP API tests; fetch_documents is replaced by fakes
    ├── unit/test_chunk.py # chunk_text tests; no database, network or model
    └── integration/test_db.py  # db.py tests; need DATABASE_URL and delete all rows
```

## Data flow

The CLI runs fetch → chunk → embed → store. The HTTP API only fetches:

```
policy-brief (CLI) → main() → fetch_documents(limit, term) → Federal Register API
                   → Document.model_validate() → print → save_documents()
                   → fetch_text() → chunk_text() → embed() → save_chunks() → Postgres

GET /documents?limit&term → list_documents() → fetch_documents(limit, term)
                          → Federal Register API → Document.model_validate() → JSON
```

The planned full pipeline is: fetch → chunk → embed → store → retrieve → generate → cite.

## Components

### CLI entry point: `src/policy_brief/__init__.py`
- `[project.scripts]` in `pyproject.toml` maps the `policy-brief` command to
  `policy_brief:main`, so `uv run policy-brief` calls `main()`.
- `main()` fetches the 5 newest "housing" documents, prints and saves them, then chunks
  and embeds the text of any that don't have chunks yet.
- Commits after saving documents and after each document's chunks, so a failure partway
  keeps the work already done.
- Depends on: `fetch.py`, `chunk.py`, `embed.py`, `db.py`.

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

### Embedder: `src/policy_brief/embed.py`
- Runs `BAAI/bge-small-en-v1.5` locally with `sentence-transformers`. It returns 384
  numbers per chunk and reads up to 512 tokens; text past that is ignored.
- Loads the model on first use, so the HTTP API starts without it.

### Database: `src/policy_brief/db.py`
- `documents` holds one row per document. `chunks` holds the text and vector of each
  chunk, keyed by document number and position.
- The `VECTOR(384)` column must match the model. Changing to a model with another size
  means rebuilding the `chunks` table.
- Depends on: `psycopg`, `pgvector`, and `DATABASE_URL`.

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
