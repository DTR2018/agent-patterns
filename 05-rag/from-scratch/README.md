# RAG - from-scratch

No framework: minimal RAG written by hand

## Setup (uv)

First time you build this version:

```bash
uv init --bare --name rag-from-scratch
uv add anthropic numpy python-dotenv
uv add --editable ../../shared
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
