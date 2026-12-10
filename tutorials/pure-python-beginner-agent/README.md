# Pure-Python agent for beginners

Based on Tech With Tim, Building AI Agents in Pure Python - Beginner Course: 
https://www.youtube.com/watch?v=c9AnqCeyxbI

ONE-LINE SUMMARY OF WHAT THIS TUTORIAL BUILDS.

| Step | File | Adds | Pattern |
|---|---|---|---|
| 0 | `v0_....py` | | |

### Setup (uv)
Run these from this folder. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.
```bash
cd tutorials/pure-python-beginner-agent
```

### First time only: create the project
```bash
uv init --bare --name pure-python-beginner-agent
```

### Install the packages
Add other packages as the video needs them, for example `uv add pydantic` or `uv add mcp`.
```bash
uv add openai python-dotenv
uv sync
```

### Create your .env (never commit it)
Copy the template, then set `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`. Use the command for your shell:
```bash
cp .env.example .env
```

### Run a step
```bash
uv run python v0_....py
```

## Notes

- No `uv venv` or activation step: `uv add`, `uv sync` and `uv run` create and use `.venv` in this folder.
- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
- On another machine, or after a `git pull` that changes `uv.lock`, run `uv sync`.
- If the video has a `requirements.txt`, `uv add -r requirements.txt` adds everything in it.

## Changes from the original

- 
