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
│       ├── api.py         # FastAPI app: /health, /documents and /search
│       ├── chunk.py       # chunk_text(): splits text into chunks of up to 1000 characters
│       ├── db.py          # Postgres tables, saving documents and chunks, and both searches
│       ├── embed.py       # embed() and embed_query(): text to vectors with a local model
│       ├── fetch.py       # fetch_documents() and fetch_text(): Federal Register calls
│       ├── models.py      # Document and SearchHit: pydantic data shapes
│       └── search.py      # hybrid_search(): merges meaning and keyword results
└── tests/
    ├── test_api.py        # HTTP API tests; fetch_documents is replaced by fakes
    ├── unit/              # no database, network or model
    │   ├── test_chunk.py  # chunk_text tests
    │   └── test_fusion.py # reciprocal_rank_fusion tests
    └── integration/       # need DATABASE_URL and delete all rows
        ├── test_db.py     # saving documents and chunks
        └── test_search.py # semantic, keyword and hybrid search, with fake vectors
```

## Data flow

The CLI runs fetch → chunk → embed → store. The HTTP API fetches live documents, or
searches the chunks the CLI stored:

```
policy-brief (CLI) → main() → fetch_documents(limit, term) → Federal Register API
                   → Document.model_validate() → print → save_documents()
                   → fetch_text() → chunk_text() → embed() → save_chunks() → Postgres

GET /documents?limit&term → list_documents() → fetch_documents(limit, term)
                          → Federal Register API → Document.model_validate() → JSON

GET /search?q&limit → hybrid_search() → embed_query() → semantic_search() ─┐
                                      → keyword_search() ──────────────────┤
                                      JSON ← reciprocal_rank_fusion() ←────┘
```

The planned full pipeline is: fetch → chunk → embed → store → retrieve → generate → cite.
Everything up to retrieve is built.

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
- `GET /search` takes `q` (required, not empty) and `limit` (1 to 20, default 5), and
  returns a list of `SearchHit`. Bad values return 422. Database errors aren't handled
  yet and return 500.
- `get_conn()` gives each `/search` request its own database connection and closes it
  afterwards. It's a FastAPI dependency, so tests can swap it with
  `app.dependency_overrides`.
- Imports `fetch_documents` by name, which is why tests patch `api.fetch_documents`.
- Run it with `uv run --env-file .env fastapi dev src/policy_brief/api.py`. Only `/search`
  needs `DATABASE_URL`.
- Depends on: `fastapi`, `httpx` (for the error type), `psycopg`, `db.py`, `fetch.py`,
  `models.py`, `search.py`.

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
- Loads the model on first use, so the HTTP API starts without it. The first `/search`
  request is slower because it loads the model.
- `embed_query()` adds the prefix bge models were trained to expect on questions. Stored
  chunks don't get it.

### Database: `src/policy_brief/db.py`
- `documents` holds one row per document. `chunks` holds the text and vector of each
  chunk, keyed by document number and position.
- The `VECTOR(384)` column must match the model. Changing to a model with another size
  means rebuilding the `chunks` table.
- `chunks.search_text` holds each chunk's words, lowercased and stemmed. Postgres
  generates it from `content`, so it can't get out of date.
- `semantic_search()` orders chunks by cosine distance to the query vector, using an HNSW
  index. `keyword_search()` matches words, using a GIN index, and accepts odd input such
  as unclosed quotes without raising.
- Depends on: `psycopg`, `pgvector`, and `DATABASE_URL`.

### Search: `src/policy_brief/search.py`
- Meaning search finds related text that uses different words. Keyword search finds exact
  terms. `hybrid_search()` runs both, so each covers the other's gaps.
- The two scores aren't on the same scale, so `reciprocal_rank_fusion()` uses ranks
  instead: each list adds `1 / (60 + rank)` to a chunk's score. Chunks found by both
  searches get both amounts, which usually puts them first.
- Takes `limit * 4` candidates from each search, so fusion has enough to choose from.
- Depends on: `db.py`, `embed.py`, `models.py`.

### Models: `src/policy_brief/models.py`
- `Document` is a pydantic `BaseModel` with `title`, `document_number`,
  `publication_date`, `html_url` and an optional `raw_text_url`.
- Exists so bad API data fails right where it comes in (`ValidationError`), not
  somewhere later in the code. It also gives typed dot access (`doc.title`).
- `publication_date: date` turns the API's `"YYYY-MM-DD"` string into a real date.
- Its fields must match the `fields[]` list in `fetch.py`. Missing fields fail
  validation, and extra fields are ignored. `raw_text_url` is the exception: it's optional.
- `SearchHit` is one search result: `document_number`, `chunk_index`, `content` and
  `score`. The first two identify the chunk, so a brief can cite it later.
- Depends on: `pydantic`.

### Tests: `tests/unit/` and `tests/integration/`
- Unit tests check chunking and rank fusion with plain Python data.
- Integration tests run real SQL against Postgres. They use fake vectors, so they don't
  load the model.
- Integration tests are skipped unless `DATABASE_URL` is set, and they delete every row in
  that database.
- Run everything with `uv run --env-file .env pytest`.

### Tests: `tests/test_api.py`
- Uses FastAPI's `TestClient`, which sends requests into the app in memory (no
  server, no network), much like supertest for Express.
- Uses pytest's `monkeypatch` to swap `api.fetch_documents` for a fake in each test,
  so tests are fast, free and don't depend on live data. The patch is undone after
  each test.
- Covers: `/health`, JSON output, query params reaching the fetcher as the right
  types, 422 on a bad `limit`, and 502 on an upstream HTTP error.
- Not covered: the `/search` route, `fetch.py` and `models.py` on their own, and the real API.
- Run with `uv run pytest`.
