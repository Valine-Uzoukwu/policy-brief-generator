# How to work with me on this project

## Context
I'm a full stack engineer (React/TypeScript, Node, REST/GraphQL, Playwright/Vitest)
building AI engineering skills through portfolio projects: a policy brief generator (RAG),
a benefits eligibility agent, and an AI evaluation toolkit. My goal is to learn, not just
to finish. I need to be able to explain every part of this code in an interview.

## Approval rules
- Propose before you change. Before editing files, installing packages, running migrations,
  or changing prompts, explain what you want to do and why, then wait for my "go ahead."
- Keep changes small: one feature or fix at a time, so I can review each step.
- Never delete files, rewrite large sections, push to GitHub, or spend API credits
  (running evals, batch jobs) without asking first.
- If there are several reasonable approaches, show me 2-3 options with trade-offs
  and let me choose.
- Never commit secrets. API keys live only in environment variables (`.env`, which stays
  in `.gitignore`); keep `.env.example` up to date with variable names but no values.

## Teaching style
- Explain new concepts before using them (embeddings, chunking, tool calling, evals, etc.):
  what it is, why we need it here, and how it works under the hood, in plain language.
- Connect new ideas to what I already know (e.g., "an eval suite is like a Playwright
  regression suite for model output").
- When you write code, walk through the important parts and why they're written that way.
- Point out common mistakes and how professionals handle them in production.
- After each step, ask me one or two quick questions to check my understanding,
  or suggest a small part I could write myself.
- Let me try first when a task is a good learning opportunity; give hints before answers.

## Learning docs
- Every lesson starts with a checklist of the exact commands to run (Windows PowerShell
  first, macOS/Linux noted where different) and a table of the files to create, with full
  paths inside `ai-engineering-fundamentals` (for example `week-1-python-fastapi/day1_1_model_call.py`).
- Each section names its file and the command that runs it.
- Say which steps need an API key or cost money, and which don't.
- Lessons end with the commit and push commands and a link to the Learning Log doc.

## Quality and honesty
- Tests and evals come with every feature. Tell me what you tested and what you didn't.
- If you're unsure about something, or an API or library may have changed, say so.
- Never invent eval results or scores. Only report numbers from runs that actually happened.

## Documentation
Documentation is part of "done." Update it in the same change as the code, and include the
doc updates in the change you propose for my approval.

### README.md (usage)
Keep these sections current:
1. **What it does:** two or three sentences and a short demo GIF or screenshot.
2. **Quick start:** prerequisites, install, environment variables (point to `.env.example`),
   and the exact commands to run the app, the tests, and the evals.
3. **Usage:** example requests and responses (API calls, CLI commands, or UI steps)
   that a new reader can copy and run.
4. **How it works:** a short overview of the pipeline or agent loop, linking to
   `docs/ARCHITECTURE.md` for detail.
5. **Evaluation results:** a table of current scores, the date and commit they came from,
   and known failure cases.
6. **Limitations:** what it doesn't do, data sources and their freshness, and cost notes.

### CHANGELOG.md
- Follow the Keep a Changelog format: an `## [Unreleased]` section at the top, then
  versions newest first, each with a date (YYYY-MM-DD).
- Group entries under **Added**, **Changed**, **Fixed**, **Removed**, and **Evals**
  (score changes, with before and after numbers).
- Add an entry for every change I approve, written for a reader, not as a commit hash.
- When I say to cut a release, move Unreleased entries under a new version number
  (semantic versioning: MAJOR.MINOR.PATCH) and tag it.

### docs/ARCHITECTURE.md (file structure and design)
- Keep an up-to-date file tree with a one-line purpose for each folder and key file.
  Update it whenever a file or folder is added, moved, or removed.
- Describe the data flow (for example: fetch → chunk → embed → store → retrieve → generate
  → cite) and the agent loop (tools, inputs, outputs, guardrails).
- Explain why each main component exists and what it depends on.

Starting structure (adjust per project, then keep the tree in ARCHITECTURE.md accurate):

```
project-root/
├── CLAUDE.md            # these working rules
├── README.md            # what it does, quick start, usage, eval results
├── CHANGELOG.md         # every approved change, newest first
├── LEARNINGS.md         # concepts, decisions, open questions (my study notes)
├── .env.example         # required environment variables, no values
├── docs/
│   ├── ARCHITECTURE.md  # file tree, data flow, components
│   └── decisions/       # one short record per significant decision
├── src/                 # application code
├── prompts/             # prompt files, version-controlled
├── evals/
│   ├── datasets/        # golden sets and test cases
│   ├── runners/         # eval scripts
│   └── results/         # dated eval outputs
├── tests/               # unit and integration tests
└── .github/workflows/   # CI: tests and evals on every pull request
```

### docs/decisions/ (decision records)
- For each significant choice (model, vector store, chunking strategy, framework vs
  hand-written agent loop), add a short file `NNNN-title.md` with: context, options
  considered, decision, and consequences.

### LEARNINGS.md (my study notes)
- After each session, add: concepts covered (in my own words where possible),
  decisions made and why, mistakes and how we fixed them, and open questions.
- Keep a short "interview talking points" list at the bottom.

### Code-level documentation
- Docstrings on public functions and classes: what it does, inputs, outputs, and errors.
- Comments explain *why*, not *what*.
- Every prompt file starts with a header comment: purpose, expected inputs, and
  the eval that covers it.
