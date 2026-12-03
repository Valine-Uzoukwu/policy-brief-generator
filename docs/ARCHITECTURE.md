# Architecture

## File tree

```
policy-brief-generator/
├── CLAUDE.md                 # working rules for AI-assisted development
├── README.md                 # what it does, quick start, usage, eval results
├── CHANGELOG.md              # every approved change, newest first
├── LEARNINGS.md              # study notes: concepts, decisions, open questions
├── .env.example              # environment variable names, no values
├── .gitignore                # keeps .env, virtual env and caches out of git
├── pyproject.toml            # dependencies, build config, pytest and ruff settings
├── uv.lock                   # exact dependency versions, like package-lock.json
├── docs/
│   ├── ARCHITECTURE.md       # this file
│   └── decisions/            # one record per significant decision
│       └── 0001-python-fastapi-uv.md
├── src/
│   └── policy_brief/         # the application package
│       ├── __init__.py       # package marker and version
│       ├── config.py         # typed settings from environment variables
│       └── main.py           # FastAPI app and routes
├── prompts/                  # prompt files, version-controlled (none yet)
├── evals/
│   ├── datasets/             # golden set and test cases (empty)
│   ├── runners/              # eval scripts (empty)
│   └── results/              # dated eval outputs (empty)
├── tests/
│   ├── conftest.py           # shared fixtures: test settings and test client
│   └── test_health.py        # tests for GET /health
└── .github/workflows/        # CI: tests and evals on every pull request (step 4)
```

## Components

- **`config.py` (settings).** One typed object holds all configuration, read from
  environment variables. It exists so secrets stay out of code and a bad value fails at
  startup. Depends on pydantic-settings.
- **`main.py` (API).** The FastAPI app. Routes get settings through dependency injection
  (`Depends(get_settings)`), so tests can swap in fake settings without touching the real
  environment. Depends on FastAPI and `config.py`.
- **`tests/`.** pytest with FastAPI's `TestClient`, which calls the app in-process with no
  real server, similar to Supertest in Node.

## Data flow

Current: `HTTP request → FastAPI route → settings → JSON response`.

Planned brief pipeline:
`fetch document → split into sections → embed → store → retrieve relevant sections →
generate brief with a model → attach a citation to every claim → return the brief`.

Evals will run the same pipeline over a golden set and score the output.

## Agent loop

Not applicable; this project is a retrieval pipeline, not an agent.
