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

Settings: `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in the `.env` at the repo root, shared by every exercise (never committed).

## Status

Not started.

## Notes

-
