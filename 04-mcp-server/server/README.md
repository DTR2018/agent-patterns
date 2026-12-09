# server

Python MCP server (Streamable HTTP) exposing the eligibility tools.

## Setup (uv)

First time you build it:

```bash
uv init --bare --name mcp-server
uv add "mcp[cli]" python-dotenv
uv add --editable ../../shared
uv add --dev pytest
```

After that, or on a fresh clone:

```bash
uv sync
uv run python server.py
uv run pytest -q
```

## Status

Not started.
