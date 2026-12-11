# Pure-Python agent for beginners

Based on Tech With Tim, Building AI Agents in Pure Python - Beginner Course:
https://www.youtube.com/watch?v=c9AnqCeyxbI

A terminal coding agent built up in three steps, from a plain chatbot to an agent that can list, read and write files and run shell commands. No agent framework: the loop and tools are plain Python. Every file is heavily commented to explain what each line does.

| Step | File | Adds | API | Pattern |
|---|---|---|---|---|
| 0 | `agent_0.py` | Chat loop with conversation history, no tools | Responses | - |
| 1 | `agent_1.py` | One tool (`read_file`) and the agent loop: repeat until no more tool calls | Responses | [01-single-agent](../../01-single-agent/), [02-tools](../../02-tools/) |
| 2 | `agent_2.py` | Four tools (`list_files`, `read_file`, `write_file`, `run_command`), a system prompt, a `TOOLS` lookup table, tool errors sent back to the model, and the chat loop from step 0 | Responses | [01-single-agent](../../01-single-agent/), [02-tools](../../02-tools/) |

## Setup (uv)

Run these from this folder. The `uv` commands are the same in PowerShell, Git Bash and Command Prompt.

```bash
cd tutorials/pure-python-beginner-agent
```
### First time only: create the project
```bash
uv init --bare --name pure-python-rag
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

Run the other steps the same way: `uv run python agent_1.py`, `uv run python agent_2.py`.

- `OPENAI_MODEL` must support the Responses API.
- Run from this folder. The tools use paths relative to the folder you run from, so step 1 finds `notes.txt` only when run here.
- Steps 0 and 2 are chats: type `exit` or `quit` to stop. Step 1 asks one fixed question about `notes.txt`, prints the answer and exits.
- Step 2 asks `Run '<command>'? [y/N]` before every shell command; anything but `y` declines it. `write_file` replaces a file's contents without asking, so try it in a folder you don't mind changing.

## Notes

- No `uv venv` or activation step: `uv sync` and `uv run` create and use `.venv` in this folder. If another project's virtual environment is still active, `uv run` warns that `VIRTUAL_ENV` doesn't match and ignores it; run `deactivate` or open a new terminal to remove the warning.
- Python 3.12 comes from the repo's `.python-version`.
- Commit `pyproject.toml` and `uv.lock`. `.venv` and `.env` stay out of Git.
- On another machine, or after a `git pull` that changes `uv.lock`, run `uv sync`.

## Changes from the original

1. Settings come from `.env` (`dotenv_values`, read from the script's own folder) instead of hard-coded values, and the script exits with a message if `OPENAI_API_KEY` or `OPENAI_MODEL` is missing.
2. All steps use the Responses API instead of Chat Completions: `client.responses.create(input=...)`, replies read with `response.output_text`. Step 0 keeps the original Chat Completions call commented out for comparison.
3. Tool calls are read from `response.output` (`type == "function_call"`, with `name` and `arguments` on the item), and results go back as `function_call_output` items linked by `call_id`, not as `"role": "tool"` messages.
4. Tool schemas are flat (`name`, `description`, `parameters` at the top level), the Responses API format, instead of nested under a `"function"` key.
5. The model's whole `response.output` is added to the history, so its function calls (and reasoning items, for reasoning models) are sent back alongside the tool results.
6. Extensive comments explain the Python and the agent loop, for beginners.

## Files

- `notes.txt` - sample file that step 1 asks the model to summarize
