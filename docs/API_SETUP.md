# Sprint 01 — Environment & API Setup

This document guides you through setting up the local environment and validating core SDKs/APIs.

## Prerequisites
- Python 3.13 (or 3.11+ if you adjust pyproject)
- Windows, macOS, or Linux
- ffmpeg binary on PATH (optional; tests will skip if missing)

## Install uv (once)
```
pipx install uv  # or: pip install uv
```

## Project setup
```
uv sync
```

## Environment variables (.env)
Copy .env.example to .env and set your keys:
- ASSEMBLYAI_API_KEY
- OPENAI_API_KEY
- PEXELS_API_KEY
- UNSPLASH_ACCESS_KEY
- (optional) BUDGET_DAILY_LIMIT, PEXELS_RATE_LIMIT_PER_HOUR, UNSPLASH_RATE_LIMIT_PER_HOUR

## spaCy model
If the CLI download fails, install via pip directly:
```
uv run python -m pip install \
  https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

## Running tests
```
uv run pytest -q
```
Tests are network-free and use mocks. Health/config checks work without API keys; integration tests skip where dependencies/binaries are absent.

## Optional: run API (when FastAPI present)
See README for a minimal app entrypoint. Health endpoints are exposed at /health.

