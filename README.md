# Policy Brief Generator

Paste or pick a federal rule or bill and get a plain-English brief where every claim cites
the section it came from, backed by an evaluation suite that measures how often it is right.

> **Status: foundation.** The web service runs and is tested. Document loading, briefs and
> evals arrive in the next steps (see [CHANGELOG.md](CHANGELOG.md)). A demo GIF will go here
> once there is something to show.

## Quick start

**Prerequisites:** Python 3.11+ and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/Valine-Uzoukwu/policy-brief-generator.git
cd policy-brief-generator
cp .env.example .env     # fill in values; .env is git-ignored, never commit it
uv sync                  # create .venv and install exact versions from uv.lock
```

Environment variables are listed in [.env.example](.env.example). None are required yet;
`ANTHROPIC_API_KEY` will be needed once the model wrapper lands.

| Task | Command |
| --- | --- |
| Run the app | `uv run uvicorn policy_brief.main:app --reload` |
| Run the tests | `uv run pytest` |
| Lint and format check | `uv run ruff check . && uv run ruff format --check .` |
| Run the evals | Not available yet |

## Usage

With the app running, check that it is up:

```bash
curl http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.0","environment":"development","model_configured":false}
```

`model_configured` says whether an API key is set, never the key itself. Interactive API
docs are at http://127.0.0.1:8000/docs.

## How it works

Today it is a FastAPI service with typed settings and one health endpoint. The planned
pipeline is: fetch a document from the Federal Register or Congress.gov, split it into
sections, embed and store them, retrieve the relevant sections, generate a brief, and link
every claim to its source section. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Evaluation results

No evals have run yet, so there are no scores. Planned metrics: fact accuracy against a
hand-checked golden set, grounding (does the cited section support the claim), and refusal
rate on questions the document does not answer.

| Metric | Score | Date | Commit |
| --- | --- | --- | --- |
| None yet | | | |

**Known failure cases:** none recorded yet.

## Limitations

- Does not load or summarize documents yet.
- **Data sources (planned):** Federal Register API and Congress.gov API. Briefs will be only
  as current as the document fetched; there is no automatic refresh.
- **Cost:** the app makes no model calls yet, so it costs nothing to run. Cost per brief and
  per eval run will be logged once model calls are added.
