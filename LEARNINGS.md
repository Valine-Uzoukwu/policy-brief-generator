# Learnings

Study notes, added after each lesson. Rewrite these in your own words where you can.

## Lesson 1: Project setup

### Concepts covered
- **uv**: one tool that installs Python, creates the virtual environment (`.venv`) and
  manages dependencies (`uv add`, `uv sync`). `uv.lock` pins exact versions, like
  `package-lock.json` does in Node.
- **Entry points**: `[project.scripts]` in `pyproject.toml` turns a function into a shell
  command (`policy-brief = "policy_brief:main"`). This is like `"bin"` in `package.json`.
- **src layout**: code lives in `src/policy_brief/`, so it's imported as an installed
  package and not by accident from the project root.

### Decisions and why
- **Start fresh on `main`**: rebuild one small piece per lesson so every part can be
  explained. The old skeleton is on `archive/skeleton-2026-12`.

## Lesson 2: First API fetch

### Concepts covered
- **httpx query params**: passing a dict as `params` builds the query string for you.
  A list value becomes repeated params, so `"fields[]": ["title", "html_url"]` turns into
  `?fields[]=title&fields[]=html_url`.
- **`fields[]` in the Federal Register API**: limits which fields come back for each
  document. Smaller responses are faster, but code can't read a field you didn't ask for.
  Removing `publication_date` from `fields[]` while `main()` still reads it raises a
  `KeyError`. `fields[]` is an agreement between the request and the code that reads
  the response.
- **Timeouts and `raise_for_status()`**: always set a timeout on network calls. Turn
  HTTP error codes into exceptions so failures are loud.

### Decisions and why
- **httpx instead of requests**: modern API, and it supports async, which will be useful
  later for parallel fetches and streaming.

### Mistakes and fixes
- Fixed in Lesson 3: `print(f"{doc['title'], doc['publication_date']}")` printed a tuple,
  because the comma inside `{}` makes a tuple.
- Fixed in Lesson 3: a list comprehension used only to print. Replaced with a `for` loop.

### Open questions
- How should `limit` and `term` come from the command line (`argparse`, `typer`)?
- How should `fetch_documents` be tested without calling the live API (mocking httpx,
  `respx`, recorded fixtures)?
- Missing fields: `doc.get()` (no crash, but can hide problems) or validating the
  response against a Pydantic schema (fails loudly)?

## Lesson 3: Typed documents with pydantic

**Goal:** `fetch_documents` returns `Document` objects instead of dicts.

**Notes**
- used pydantic to create models for doc -> esnures that they fit desired shape 
- used . to reach object fields doc["title"] became doc.title, the first was a dictonart the second is an object 
- 





## Lesson 4: FastAPI endpoint

**Goal:** serve documents over HTTP with FastAPI.

### Concepts covered
- **FastAPI query params**: function arguments become query parameters. Type hints
  do the conversion (`?limit=3` arrives as the int `3`), and a bad value gets a 422
  before my code runs.
- **Mapping upstream errors**: an `HTTPStatusError` from the Federal Register becomes
  a 502 Bad Gateway with a fixed message. 502 means "the service behind me failed",
  not "I'm broken".

### Open questions
- Timeouts and connection errors (`httpx.TimeoutException`, `httpx.ConnectError`)
  aren't caught, so they return 500. Catch `httpx.HTTPError` instead, or handle them
  separately (504 for a timeout)?

## Lesson 5: Testing API endpoints

**Goal:** test the API without the network.

### Concepts covered
- **TestClient**: wraps the app so tests can call `client.get(...)`. Requests go
  into the app in memory through ASGI. It's like `supertest(app)`.
- **monkeypatch: patch where it's used**: the API would end up calling the real fetch
  if I patched `policy_brief.fetch`, because `from .fetch import fetch_documents`
  copied the name into `api`. So I patch `api.fetch_documents`.
- **Recording calls**: a `calls` list inside the fake records its arguments, like
  `vi.fn().mock.calls`.

### Mistakes and fixes
- Asserted on `response.calls`. A response has no `.calls`. The list is my own
  `calls` variable, so the assert is `calls == [(3, "housing")]`.

### Open questions
- How to test `fetch.py` itself without the live API (`respx`, or
  `httpx.MockTransport`)?

## Interview talking points
- I use uv for reproducible Python environments and lockfiles, and an entry point
  for the CLI.
- The fetch layer asks the API for only the fields it needs, sets a timeout, and turns
  HTTP errors into exceptions.
- API responses are validated with pydantic, so bad data fails at the boundary.
- The API is tested with FastAPI's TestClient and pytest monkeypatch, so the tests
  never hit the network. I patch where a function is used, not where it's defined.
- Upstream failures become a 502 with a safe message, and bad input gets a 422 from
  FastAPI's type-driven validation.
