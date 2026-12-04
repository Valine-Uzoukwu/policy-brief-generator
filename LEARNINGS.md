# Learnings

Project decisions, mistakes and interview talking points for this repo. Daily study notes
live in the [Learning Log](https://claude.ai/artifact/2rJA4g83rU77VugkdHihaC).

## 2026-12-03: Project foundation

### Concepts covered
- **FastAPI dependency injection:** a route asks for what it needs with `Depends(...)`,
  and FastAPI supplies it. Tests swap the real dependency through `app.dependency_overrides`,
  similar to mocking a module in Vitest, but scoped to the app.
- **Typed settings:** pydantic-settings reads environment variables into a typed class, so
  a bad or missing value fails at startup.
- **`src/` layout:** code lives under `src/` and is installed as a package, so tests run
  against the package as it would ship.
- **uv and `uv.lock`:** the Python equivalent of npm and `package-lock.json`.

### Decisions made
- Python, FastAPI and uv ([decision 0001](docs/decisions/0001-python-fastapi-uv.md)).

### Mistakes and fixes
- Lint flagged `settings: Settings = Depends(get_settings)` (ruff rule B008, a function call
  in a default argument). Fixed with `Annotated[Settings, Depends(get_settings)]`, which is
  the style FastAPI now recommends.

### Open questions
- Which model API to use (Anthropic suggested) and what monthly budget?
- Which policy area to start the golden set with?

## Interview talking points
- Why the health endpoint reports whether a key is set but never the key itself.
- How dependency overrides make FastAPI routes testable without touching real config.
