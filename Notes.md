# Policy Brief Generator: Notes

## Lesson 1: Initial Aetup

- `src/policy_brief/` is where the code lives.
- `__init__.py` where `main ()` lives controls/start everything 

## Lesson 2: Fetch API

- Used `httpx` to create a fetch request to the Federal Register URL.
- Defined the parameters and return structure.
- Made `main` in `__init__.py` call fetch directly.

## Lesson 3: Data models

- Defined `Document` objects for the data using pydantic in `models.py`.
  `Document` inherits from `BaseModel`.

## Lesson 4: FastAPI endpoint

- fastAPI is s sever, fetch.py is the client that querey the given url
- later app will interface with fastAPI to use fetch 
  
