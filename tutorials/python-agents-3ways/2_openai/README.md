# 2. OpenAI Agents SDK

Based on Tech With Tim, How to Build AI Agents in Python - 3 Ways:
https://www.youtube.com/watch?v=-RTgK6qX6A8

The same coding agent as the plain-Python tutorial, with the OpenAI Agents SDK running the agent loop. You write the tools as plain Python functions and describe the agent; the SDK calls the model, runs the tools it asks for and repeats until it has an answer.

| File | What it does |
|---|---|
| `agent.py` | One agent with four tools: list files, read file, write file, run command. A chat that remembers earlier turns through a `SQLiteSession`. |
| `handoff_guardrail.py` | A Triage agent hands each request to a Coder (all four tools) or an Explainer (read-only tools). An input guardrail stops requests that look destructive. |

## Setup (uv)

Run these from this folder. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.

```bash
cd tutorials/python-agents-3ways/2_openai
uv init --bare --name 2_openai
uv add openai-agents python-dotenv
uv sync
```

`uv init` creates `pyproject.toml` and `uv add` records the packages in it and in `uv.lock`. If the folder already has a `pyproject.toml` (for example after cloning this repo), `uv init` stops with an error saying `pyproject.toml` already exists. That is expected: skip it and carry on with `uv add` and `uv sync`.

The SDK is installed as `openai-agents` but imported as `agents`. Don't `uv add agents`: that is an unrelated package.

### Create your .env (never commit it)
Copy the template, then set `OPENAI_API_KEY` and `OPENAI_MODEL_NAME`:
```bash
cp .env.example .env
```

### Run
```bash
uv run python agent.py
uv run python handoff_guardrail.py
```

Both are chats: type `exit` or `quit` to stop.

- Run from this folder: the tools use paths relative to the folder you run from.
- The run command tool asks `Run '<command>'? [y/N]` before every shell command; anything but `y` declines it. Commands run in `cmd.exe` on Windows.
- Write file replaces a file's contents without asking, so try it in a folder you don't mind changing.
- `agent.py` remembers the conversation only while it runs: the session is kept in memory. `handoff_guardrail.py` has no session, so every message starts fresh.
- Each request may make up to 10 model calls; after that the SDK stops with a `MaxTurnsExceeded` error.
- If a tool fails, the model sees only "An error occurred while running the tool.", not the actual error.
- The guardrail runs at the same time as the Triage agent, not before it. A handoff to the Coder or Explainer waits for the guardrail to pass.
- The SDK sends a trace of each run to your OpenAI account by default (Traces in the OpenAI dashboard). Set `OPENAI_AGENTS_DISABLE_TRACING=1` to turn it off.

## Notes

- No `uv venv` or activation step: `uv sync` and `uv run` create and use `.venv` in this folder. If another project's virtual environment is still active, `uv run` warns that `VIRTUAL_ENV` doesn't match and ignores it; run `deactivate` or open a new terminal to remove the warning.
- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
- On another machine, or after a `git pull` that changes `uv.lock`, run `uv sync`.
- `pyproject.toml` tells Ruff that `agent` is this folder's own module, so it sorts `from agent import ...` with the local imports rather than next to `agents`.

## Changes from the original

1. Settings come from `.env` with `load_dotenv()`. The scripts stop with a message if `OPENAI_API_KEY` or `OPENAI_MODEL_NAME` is missing. The SDK reads the key from the environment; the model is passed to each agent with `model=`.
2. `handoff_guardrail.py` imports the tools and the model name from `agent.py` instead of defining them again.
3. The specialists' instructions tell them the request has already been routed to them, so they do the work instead of announcing another transfer.
4. Extensive comments in both files explain the Python and what the SDK does for you, for beginners.
