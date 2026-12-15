# One agent - openai

OpenAI Agents SDK

See also: the hand-written version in [tutorials/pure-python-agent](../../tutorials/pure-python-agent/).

## Setup (uv)

First time you build this version:

```bash
uv init --bare --name single-agent-openai
uv add openai-agents python-dotenv
uv add --editable ../../shared
uv add --dev pytest
```

After that, or on a fresh clone:

```bash
uv sync
uv run python main.py
uv run pytest -q
```

Settings: `OPENAI_API_KEY` and `OPENAI_MODEL` in the `.env` at the repo root, shared by every exercise (never committed).

## Status

Not started.

## Notes

-
