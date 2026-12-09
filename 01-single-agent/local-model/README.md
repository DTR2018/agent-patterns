# One agent - local-model

Local model (for example via Ollama)

## Setup (uv)

First time you build this version:

```bash
uv init --bare --name single-agent-local-model
uv add ollama python-dotenv
uv add --editable ../../shared
uv add --dev pytest
```

After that, or on a fresh clone:

```bash
uv sync
uv run python main.py
uv run pytest -q
```

No API key needed; requires a local model server (for example Ollama) running.

## Status

Not started.

## Notes

-
