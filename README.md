# Policy Brief Generator

A tool that turns U.S. federal regulations from the Federal Register into short,
cited policy briefs. Built step by step as a learning project.

**Status:** early build (December 2026). Each lesson adds one small working piece.
The earlier skeleton is saved on the `archive/skeleton-2026-12` branch.

## What it does

Right now it fetches the newest documents from the
[Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1)
that match a search term, checks each one with pydantic, and prints its title and
publication date.
Summarising and citing come in later lessons.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+. No API key or environment
variables are needed yet: the Federal Register API is public and free.

```bash
uv sync                # install dependencies into .venv
uv run policy-brief    # run the command-line tool
```

Tests: none yet. Evals: none yet.

## Usage

```bash
uv run policy-brief
```

Example output from a real run on 2026-12-11 (search term `"air"`, limit 2):

```
Policy Brief Generator: ready. (2026-12-11)
Fetching the latest Federal Register documents...:
Amendments to Brake System Safety Standards Governing Operations Using an Electronic Air Brake Slip System (2026-12-11)
Environmental Impact Statements; Notice of Availability (2026-12-11)
```

## How it works

```
policy-brief (CLI) → fetch_documents() → Federal Register API → Document (pydantic) → print
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the file tree and details.

## Evaluation results

None yet. Evals will be added once the tool generates briefs.

## Limitations

- The search term (`"air"`) and result count (2) are hardcoded in `main()`.
  You can't pass them on the command line yet.
- If the API leaves out a field or sends the wrong type, the run stops with a
  pydantic `ValidationError`.
- Data is live from federalregister.gov on every run. Nothing is cached, so
  results change daily and the tool needs internet access.
- No tests yet.
- Cost: free. No paid APIs are used.
