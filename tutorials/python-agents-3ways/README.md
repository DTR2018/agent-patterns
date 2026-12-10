# Python agents three ways

Based on Tech With Tim, "VIDEO TITLE": VIDEO URL

ONE-LINE SUMMARY OF WHAT THIS TUTORIAL BUILDS.

| Step | File | Adds | Pattern |
|---|---|---|---|
| 0 | `v0_....py` | | |

## Setup (uv)

Run these from this folder. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.

```bash
cd tutorials/python-agents-3ways
```

### First time only: create the project

```bash
uv init --bare --name python-agents-3ways  # creates pyproject.toml only
uv add openai python-dotenv       # creates .venv and uv.lock
```

Add other packages as the video needs them, for example `uv add pydantic` or `uv add mcp`.

### Create your .env (never commit it)

Copy the template, then set `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`. Use the command for your shell:

| Shell | Command |
|---|---|
| PowerShell | `Copy-Item .env.example .env` |
| Git Bash | `cp .env.example .env` |
| Command Prompt | `copy .env.example .env` |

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
