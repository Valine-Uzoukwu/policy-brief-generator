# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- README now shows the six-week build plan, and CLAUDE.md includes the rules for lesson docs.
- Build plan: week 5 now ends with a React front end that streams briefs as they generate, replacing the earlier "small UI".

### Added
- FastAPI service with a `GET /health` endpoint that reports status, version, environment
  and whether a model API key is configured (without revealing the key).
- Typed settings loaded from environment variables or a local `.env` file, with
  `.env.example` listing the variable names.
- pytest tests for the health endpoint, and ruff for linting and formatting.
- Project layout for source code, prompts, eval datasets, runners and results, and CI.
- Project docs: README, this changelog, architecture overview, first decision record,
  learning notes and working rules (CLAUDE.md).
