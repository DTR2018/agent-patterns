# Pure-Python RAG

Based on Tech With Tim, How to Build RAG From Scratch in 50 Lines of Python - Full Tutorial:
https://www.youtube.com/watch?v=f9uAG3AQGWM

A question-answering bot over local Markdown files: split into paragraphs, embed with OpenAI, find the closest three, and answer from them only.

| Step | File | Adds | Pattern |
|---|---|---|---|
| 0 | `rag.py` | Embeddings, cosine-similarity retrieval, grounded answer | [05-rag](../../05-rag/) |

### Setup (uv)
Run these from this folder. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.
```bash
cd tutorials/pure-python-rag
```

### First time only: create the project
```bash
uv init --bare --name pure-python-rag
```

### Install the packages
Add other packages as the video needs them, for example `uv add pydantic` or `uv add mcp`.
```bash
uv add openai python-dotenv
uv add numpy
uv sync
```

### Create your .env (never commit it)
Copy the template, then set `OPENAI_API_KEY`, `OPENAI_MODEL_NAME` and `EMBED_MODEL` in `.env`.
Use the command for your shell:
```bash
cp .env.example .env
```

### Run a step
```bash
uv run python rag.py
```

It indexes `docs/` once at startup, then asks for questions. Type `exit` or `quit` to stop.

## Notes

- No `uv venv` or activation step: `uv add`, `uv sync` and `uv run` create and use `.venv` in this folder.
- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
- On another machine, or after a `git pull` that changes `uv.lock`, run `uv sync`.
- If the video has a `requirements.txt`, `uv add -r requirements.txt` adds everything in it.

## Files

- `docs/` - made-up sample documents: a bakery handbook and two short essays on AI. Each paragraph becomes one chunk; `# Title` lines are skipped.

## Changes from the original

- Uses OpenAI for embeddings and answers instead of Ollama (`nomic-embed-text`, `qwen3:4b-instruct`).
- Settings come from `.env`; the script stops with a message if any is missing.
