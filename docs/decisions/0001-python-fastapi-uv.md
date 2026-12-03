# 0001: Python, FastAPI and uv for the service

**Date:** 2026-12-03
**Status:** Accepted

## Context

The project needs an HTTP API around a retrieval and generation pipeline, a test setup, and
a reproducible way to install dependencies. The goal is AI engineering experience that
transfers to jobs, so the stack should match what AI teams commonly use.

## Options considered

**Language and framework**
- *Python + FastAPI:* the default language for AI work, with the best model SDKs and data
  libraries. FastAPI gives typed request and response models and auto-generated API docs.
- *Node + Express/Fastify:* familiar, but most AI tooling and job postings assume Python.

**Package management**
- *uv:* one fast tool for the virtual environment, installs and a lockfile; the closest
  equivalent to npm with `package-lock.json`.
- *pip + venv:* built into Python, but no lockfile without adding pip-tools.
- *Poetry:* mature, with a lockfile, but slower and losing ground to uv.

## Decision

Python with FastAPI, managed with uv. Code lives in a `src/` layout, so tests import the
installed package rather than whatever happens to be in the current folder.

## Consequences

- Contributors need uv installed; every command runs through `uv run`.
- `uv.lock` is committed so every machine and CI run installs the same versions.
- The `src/` layout needs a build backend (hatchling) in `pyproject.toml`, which is a little
  extra config compared with a flat layout.
