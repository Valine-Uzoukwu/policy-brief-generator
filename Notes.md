# Policy Brief Generator: Notes

## Lesson 1: Initial setup

- `src/policy_brief/` is where the code lives.
- `__init__.py` is where `main()` lives. It controls/starts everything.

## Lesson 2: Fetch API

- Used `httpx` to create a fetch request to the Federal Register URL.
- Defined the parameters and return structure.
- Made `main` in `__init__.py` call fetch directly.

## Lesson 3: Data models

- Defined `Document` objects for the data using pydantic in `models.py`.
  `Document` inherits from `BaseModel`.

## Lesson 4: FastAPI endpoint

- FastAPI is a server, `fetch.py` is the client that queries the given URL.
- Later the app will interface with FastAPI to use fetch.

## Lesson 5: Testing API endpoints

- You can use monkeypatch to control API behavior by mocking its fetch calls:

```python
def fake_fetch(limit: int = 5, term: str = "") -> list[Document]:
    return calls.append((limit, term)) or []  # record args, then return empty list

monkeypatch.setattr(api, "fetch_documents", fake_fetch)
```

- You mock `api.fetch_documents` (the copy the API imported) and not the original in
  `fetch.py`, because otherwise the API will still call the real fetch and hit the
  actual endpoints.

## Lesson 6: Save Documents to db

- Psycopg’s `cur.rowcount` is generally either:
    - 1: one row was inserted
  - 0: no row was inserted because of the conflict
- 