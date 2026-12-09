# Multi-agent: orchestrator - anthropic

Claude Agent SDK

## Setup (uv)

First time you build this version:

```bash
uv init --bare --name multi-agent-orchestrator-anthropic
uv add claude-agent-sdk python-dotenv
uv add --editable ../../../shared
uv add --dev pytest
```

After that, or on a fresh clone:

```bash
uv sync
uv run python main.py
uv run pytest -q
```

Key: `ANTHROPIC_API_KEY` in this folder's `.env`, loaded with `python-dotenv` (never committed).

## Status

Not started.

## Notes

-
