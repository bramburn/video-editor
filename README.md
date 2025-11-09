# AI Video Repurposing Platform (Sprint 01)

Environment and API setup for the early planning/infra sprint.

## Quick start

- Install uv (once): `pipx install uv` (or `pip install uv`)
- Install deps: `uv sync`
- Install spaCy model (if needed):
  - `uv run python -m pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl`
- Copy `.env.example` to `.env` and set your API keys
- Run tests: `uv run pytest -q`

More details: see `docs/API_SETUP.md` and `PRDs/01-environment-api-setup/`.

## Health & Webhooks

Routers are provided under `src/api/health_endpoints.py` and `src/webhooks/assemblyai_webhook.py`.

## License

MIT
