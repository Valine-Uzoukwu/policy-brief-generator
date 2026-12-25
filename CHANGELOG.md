# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added
- Project set up with uv: `pyproject.toml`, a `src/` layout, and a `policy-brief`
  command-line entry point.
- `fetch_documents(limit, term)` in `src/policy_brief/fetch.py`. It gets the newest
  Federal Register documents that match a search term, and asks the API for only the
  title, document number, publication date and URL.
- The `policy-brief` command prints the title and date of the 2 newest documents
  that match "air".
- `Document` model in `src/policy_brief/models.py`. It uses pydantic to check each
  API result and turns `publication_date` into a real date.
- Documentation: README sections, this changelog, `docs/ARCHITECTURE.md` and
  `LEARNINGS.md`.
- HTTP API in `src/policy_brief/api.py` (FastAPI): `GET /health`, and
  `GET /documents` with optional `limit` and `term` query parameters. A non-number
  `limit` returns 422.
- If the Federal Register API returns an HTTP error, `/documents` responds with 502
  and a fixed message, without passing on the upstream details.
- First tests: `tests/test_api.py` has 5 tests for the HTTP API. They replace
  `fetch_documents` with fakes, so they need no network. Run them with `uv run pytest`.
- Dependencies: `fastapi[standard]`, and `pytest` as a dev dependency.
- The `policy-brief` command now splits each document's full text into chunks, embeds
  them and stores them in a new `chunks` table. Documents already done are skipped.
- `embed()` in `src/policy_brief/embed.py` runs `BAAI/bge-small-en-v1.5` locally
  (384-number vectors, no API key). The first run downloads the model.
- `has_chunks()` and `save_chunks()` in `src/policy_brief/db.py`.
- Dependencies: `pgvector` and `sentence-transformers`.
- `GET /search` finds stored chunks that match a question. It takes `q` (required) and
  `limit` (1 to 20, default 5), and returns the best matches first.
- Hybrid search in `src/policy_brief/search.py`. It searches by meaning and by keyword,
  then merges the two rankings with reciprocal rank fusion.
- A `search_text` column and two search indexes on the `chunks` table. Running
  `policy-brief` adds them to an existing database.
- Tests for rank fusion, and database tests for semantic, keyword and hybrid search.

### Changed
- `fetch_documents` returns `Document` objects instead of raw dicts, so fields are
  read as `doc.title` and a bad API response fails with a clear error.
- Added `pydantic` as a dependency.
- Clearer comments and docstring for `main()` in `src/policy_brief/__init__.py`,
  including a corrected note that `with connect()` commits on success.

### Fixed
- The chunking loop in `main()` called functions that didn't exist or weren't imported,
  and used the database connection after it was closed.
- `main()` commits after saving documents and after each document's chunks, so one
  failed download no longer undoes earlier work.
- The `policy-brief` command printed each result as a Python tuple. It now prints
  `Title (YYYY-MM-DD)`.
- `connect()` in `src/policy_brief/db.py` returned a connection that was already
  closed. It now returns an open connection for the caller to close.
- `connect()` now raises `KeyError` when `DATABASE_URL` is missing, as its docstring
  says, instead of passing `None` to psycopg.

### Removed
- The earlier FastAPI skeleton was cleared from `main` so the project can be rebuilt
  step by step. It's kept on the `archive/skeleton-2026-12` branch.
