# Multi-agent: orchestrator - google

Google Agent Development Kit (ADK)

## Setup (uv)

First time you build this version:

```bash
uv init --bare --name multi-agent-orchestrator-google
uv add google-adk python-dotenv
uv add --editable ../../../shared
uv add --dev pytest
```

After that, or on a fresh clone:

```bash
uv sync
uv run python main.py
uv run pytest -q
```

Settings: `GOOGLE_API_KEY` and `GOOGLE_MODEL` in the `.env` at the repo root, shared by every exercise (never committed).

## Status

Not started.

## Notes

-
