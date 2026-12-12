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

### Changed
- `fetch_documents` returns `Document` objects instead of raw dicts, so fields are
  read as `doc.title` and a bad API response fails with a clear error.
- Added `pydantic` as a dependency.

### Fixed
- The `policy-brief` command printed each result as a Python tuple. It now prints
  `Title (YYYY-MM-DD)`.

### Removed
- The earlier FastAPI skeleton was cleared from `main` so the project can be rebuilt
  step by step. It's kept on the `archive/skeleton-2026-12` branch.
