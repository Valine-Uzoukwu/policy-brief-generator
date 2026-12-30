# Policy Brief Generator

A tool that turns U.S. federal regulations from the Federal Register into short,
cited policy briefs. Built step by step as a learning project.

**Status:** early build (December 2026). Each lesson adds one small working piece.
The earlier skeleton is saved on the `archive/skeleton-2026-12` branch.

Hybrid search is in progress on the [feature/rag-pipeline](https://github.com/Valine-Uzoukwu/policy-brief-generator/tree/feature/rag-pipeline) branch.

## What it does

Right now it fetches the newest documents from the
[Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1)
that match a search term and checks each one with pydantic. You can use it two ways:
a command-line tool that also stores the documents and their embedded text chunks in
Postgres, or an HTTP API (FastAPI) that returns the documents as JSON.
Summarising and citing come in later lessons.

## Quick start

Requires [uv](https://docs.astral.sh/uv/), Python 3.12+ and Docker (for Postgres). No API
key is needed. Copy `.env.example` to `.env` to set `DATABASE_URL`. The first CLI run
downloads the embedding model.

```bash
uv sync                                    # install dependencies into .venv
docker compose up -d --wait                # start Postgres
uv run --env-file .env policy-brief        # run the command-line tool
uv run fastapi dev src/policy_brief/api.py # run the HTTP API on http://127.0.0.1:8000
uv run pytest                              # run the tests (database tests are skipped)
uv run --env-file .env pytest              # also run the database tests
```

**Warning:** the database tests delete every row in the database `DATABASE_URL` points to.

Interactive API docs are at http://127.0.0.1:8000/docs while the server runs.
Evals: none yet.

## Usage

```bash
uv run --env-file .env policy-brief
```

Example output from a real run on 2026-12-24 (shortened):

```
Policy Brief Generator: ready. (2026-12-24)
Home Mortgage Disclosure (Regulation C) Adjustment to Asset-Size Exemption Threshold (2026-12-22)
Saved 5 new documents
2026-26085: 19 chunks  Home Mortgage Disclosure (Regulation C) Adjustment to Asset-
```

### HTTP API

| Endpoint | Query parameters | Returns |
|---|---|---|
| `GET /health` | none | `{"status": "ok"}` |
| `GET /documents` | `limit` (int, default 5), `term` (search word, default none) | JSON list of documents |

```bash
curl "http://127.0.0.1:8000/documents?limit=2&term=housing"
```

Example response from a real run on 2026-12-14:

```json
[
  {
    "title": "Streamlining Mortgage Servicing for Borrowers Experiencing Payment Difficulties; Regulation X",
    "document_number": "2026-25387",
    "publication_date": "2026-12-14",
    "html_url": "https://www.federalregister.gov/documents/2026/12/14/2026-25387/streamlining-mortgage-servicing-for-borrowers-experiencing-payment-difficulties-regulation-x"
  },
  {
    "title": "Termination of the Designation of Lebanon for Temporary Protected Status",
    "document_number": "2026-25329",
    "publication_date": "2026-12-14",
    "html_url": "https://www.federalregister.gov/documents/2026/12/14/2026-25329/termination-of-the-designation-of-lebanon-for-temporary-protected-status"
  }
]
```

Errors:
- `?limit=abc` returns **422**: FastAPI rejects it before any code runs.
- If the Federal Register API returns an HTTP error, you get **502** with
  `{"detail": "Federal Register API unavailable"}`.

## How it works

```
policy-brief (CLI) ─┐
                    ├→ fetch_documents() → Federal Register API → Document (pydantic)
GET /documents ─────┘        CLI: print, chunk, embed, store     API: JSON response
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the file tree and details.

## Evaluation results

None yet. Evals will be added once the tool generates briefs.

## Limitations

- The search term (`"housing"`) and result count (5) are hardcoded in `main()`.
  You can't pass them on the command line yet.
- If the API leaves out a field or sends the wrong type, the run stops with a
  pydantic `ValidationError`.
- The document list is live from federalregister.gov on every run, so results change
  daily and the tool needs internet access.
- Only an HTTP error status from the Federal Register API becomes a 502. A timeout
  or connection error isn't caught yet, so it returns a 500.
- Tests cover the HTTP API, `chunk.py` and `db.py`. `main()`, `embed.py`, `fetch.py` and
  `models.py` aren't tested directly, and nothing tests against the real API.
- Cost: free. No paid APIs are used.
