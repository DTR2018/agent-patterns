# Python agents three ways

Based on Tech With Tim, How to Build AI Agents in Python - 3 Ways:
https://www.youtube.com/watch?v=-RTgK6qX6A8

The same coding agent built with three frameworks. Each folder is a self-contained uv project with its own `pyproject.toml`, `uv.lock`, `.env` and README.

| Folder | Framework | Status |
|---|---|---|
| [`1_crewai`](1_crewai/) | CrewAI | Done: single agent and a two-agent crew |
| [`2_openai`](2_openai/) | OpenAI Agents SDK | Done: single agent with memory, and handoffs with a guardrail |
| `3_langgraph` | LangGraph | Not started |

## Setup (uv)

Each folder is set up on its own. Run these from `tutorials/python-agents-3ways`. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.

### 1. CrewAI
```bash
cd 1_crewai
uv init --bare --name 1_crewai
uv add crewai python-dotenv
uv sync
cp .env.example .env   # then set OPENAI_API_KEY and OPENAI_MODEL_NAME
uv run python agent.py
```

### 2. OpenAI Agents SDK
```bash
cd 2_openai
uv init --bare --name 2_openai
uv add openai-agents python-dotenv
uv sync
cp .env.example .env   # then set OPENAI_API_KEY and OPENAI_MODEL_NAME
uv run python agent.py
```

### 3. LangGraph
```bash
cd 3_langgraph
uv init --bare --name 3_langgraph
```

`uv init` creates `pyproject.toml` and `uv add` records the packages in it and in `uv.lock`. If a folder already has a `pyproject.toml` (for example after cloning this repo), `uv init` stops with an error saying `pyproject.toml` already exists. That is expected: skip it and carry on with `uv add` and `uv sync`. See each folder's README for details.

## Notes

- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
