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



**Next:** Lesson 4, a `GET /documents` endpoint with FastAPI.

## Interview talking points
- I use uv for reproducible Python environments and lockfiles, and an entry point
  for the CLI.
- The fetch layer asks the API for only the fields it needs, sets a timeout, and turns
  HTTP errors into exceptions.
- API responses are validated with pydantic, so bad data fails at the boundary.
