# Python agents three ways

Based on Tech With Tim, How to Build AI Agents in Python - 3 Ways:
https://www.youtube.com/watch?v=-RTgK6qX6A8

The same coding agent built with three frameworks. Each folder is a self-contained uv project with its own `pyproject.toml`, `uv.lock`, `.env` and README.

| Folder | Framework | Status |
|---|---|---|
| [`1_crewai`](1_crewai/) | CrewAI | Done: single agent and a two-agent crew |
| `2_openai` | OpenAI | Not started |
| `3_langgraph` | LangGraph | Not started |

## Setup

Work inside one folder at a time; see its README. In short:

```bash
cd tutorials/python-agents-3ways/1_crewai
uv sync
cp .env.example .env   # then fill in your key and model
uv run python agent.py
```

## Notes

- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
