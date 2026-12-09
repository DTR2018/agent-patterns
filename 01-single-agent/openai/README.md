# One agent - openai

OpenAI Agents SDK

Adopted from Tech With Tim YouTube:
https://www.youtube.com/watch?v=H5o1P8RMiMw

## Setup (uv)

First time you build this version:

```bash
uv init --bare --name single-agent-openai
uv add openai openai-agents mcp pydantic python-dotenv
uv add --editable ../../shared
uv add --dev pytest
```

After that, or on a fresh clone:

Copy `.env.example` to `.env` in this folder. Set `OPENAI_API_KEY` and
`OPENAI_MODEL` in `.env`. Both values are required. Use a model that supports
Chat Completions.

```bash
uv sync
uv run python agent-harness.py
uv run pytest -q
```

## Status

Interactive chat harness.

## Notes

-
