# 1. CrewAI agent

Based on Tech With Tim, How to Build AI Agents in Python - 3 Ways:
https://www.youtube.com/watch?v=-RTgK6qX6A8

The same coding agent as the plain-Python tutorial, with CrewAI running the agent loop. You describe the tools, the agent and the task; CrewAI calls the model, runs the tools it asks for and repeats until it has an answer.

| File | What it does |
|---|---|
| `agent.py` | One agent (`coder`) with four tools: list files, read file, write file, run command. Asks what to do, then runs it. |
| `crew.py` | Two agents: a planner (read-only tools) writes a plan of 5 steps or fewer, then the coder from `agent.py` follows it. |

## Setup (uv)

Run these from this folder. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.

```bash
cd tutorials/python-agents-3ways/1_crewai
uv init --bare --name 1_crewai
uv add crewai python-dotenv
uv sync
```

`uv init` creates `pyproject.toml` and `uv add` records the packages in it and in `uv.lock`. If the folder already has a `pyproject.toml` (for example after cloning this repo), `uv init` stops with an error saying `pyproject.toml` already exists. That is expected: skip it and carry on with `uv add` and `uv sync`.

### Create your .env (never commit it)
Copy the template, then set `OPENAI_API_KEY` and `OPENAI_MODEL_NAME`:
```bash
cp .env.example .env
```

### Run
```bash
uv run python agent.py
uv run python crew.py
```

- Run from this folder: the tools use paths relative to the folder you run from.
- The run command tool asks `Run '<command>'? [y/N]` before every shell command; anything but `y` declines it. Commands run in `cmd.exe` on Windows.
- Write file replaces a file's contents without asking, so try it in a folder you don't mind changing.
- CrewAI caches tool results: the same tool called twice with the same arguments may return the first result without running again.
- CrewAI may upload a trace of each run to app.crewai.com and record it in `.crewai/last_run.json` (ignored by Git).

## Notes

- No `uv venv` or activation step: `uv sync` and `uv run` create and use `.venv` in this folder. If another project's virtual environment is still active, `uv run` warns that `VIRTUAL_ENV` doesn't match and ignores it; run `deactivate` or open a new terminal to remove the warning.
- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
- On another machine, or after a `git pull` that changes `uv.lock`, run `uv sync`.

## Changes from the original

1. Settings come from `.env` with `load_dotenv()`. The script stops with a message if `OPENAI_API_KEY` or `OPENAI_MODEL_NAME` is missing; CrewAI reads both from the environment.
2. `crew.py` imports the coder and tools from `agent.py` instead of defining them again.
3. Extensive comments in `agent.py` explain the Python and what CrewAI does for you, for beginners.
