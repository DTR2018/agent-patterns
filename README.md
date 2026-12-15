# agent-patterns

Working examples of AI agent patterns: one agent, tools, MCP, RAG, multi-agent architectures, context engineering and evals.
Each pattern is small, runnable and built on one synthetic use case, so the patterns can be compared side by side.

Each pattern is built in several versions side by side: `anthropic/`, `openai/` and `google/` (each vendor's own SDK), `pure-python/` (no framework) and `langgraph/`. The patterns build on each other: 01 is one chat call, 02 adds tools and the agent loop, 03 connects to MCP servers, and so on.

## Use case

A **Utah SNAP eligibility assistant**: decide synthetic applications under a training policy manual built on real FY2025-FY2027 federal standards, cite the manual, return a typed determination with the monthly benefit, and flag cases for human review. See [shared/data](shared/data/).

## Patterns

| Folder | Pattern | What it shows |
|---|---|---|
| [01-single-agent](01-single-agent/) | One agent | One chat call with the context in the prompt; typed output that fails loudly |
| [02-tools](02-tools/) | Tool design | Agent loop with tools, allow-list and turn cap; clear descriptions, strict schemas, structured errors, plain code vs LLM step |
| [03-mcp-client](03-mcp-client/) | Use MCP | Connecting an agent and a coding agent to MCP servers |
| [04-mcp-server](04-mcp-server/) | Build MCP | Python MCP server, auth token, tool allow-list, Inspector testing |
| [05-rag](05-rag/) | RAG | Chunking by section, hybrid retrieval, citations, grounding rule |
| [06-multi-agent](06-multi-agent/) | Multi-agent | Sequential, router and orchestrator-with-subagents on the same task |
| [07-context](07-context/) | Context engineering | Compaction, state outside the context, trimming tool results, prompt caching |
| [08-evals](08-evals/) | Evals | Golden cases, test harness, baseline score, trace reading |

## Tutorials

Step-by-step walkthroughs kept intact, with links from the matching patterns:

| Folder | Source | Steps |
|---|---|---|
| [tutorials/pure-python-agent](tutorials/pure-python-agent/) | Tech With Tim, "How to Build AI Agents in Pure Python" | Chat, one tool call, agent loop, MCP, memory, full harness |

Shared synthetic data and contracts live in [shared/](shared/) (the `agent-shared` package).

## Layout

```
01-single-agent/
  README.md      the pattern and a comparison table across versions
  anthropic/     Anthropic SDK
  openai/        OpenAI SDK
  google/        Google SDK
  pure-python/   no framework
  langgraph/     LangGraph
```

- Pattern first, then version. Every version uses the same task, `shared/` contracts and data, so results compare.
- `04-mcp-server` and `08-evals` are vendor-neutral; `06-multi-agent` is architecture first, then vendor.
- Build order: Anthropic first, then OpenAI, then Google.

## Principles

- Start with the simplest option that passes the golden cases; add complexity only when the evals show it is needed.
- Keep contracts, golden cases and controls outside the framework so they survive a framework change.
- Rules that must hold go in code (hooks, permissions, validation), not only in prompts.
- Change one thing at a time and rerun the same cases.

## Setup (uv)

Install uv once: `winget install astral-sh.uv` (Windows) or see docs.astral.sh/uv. The repo pins Python 3.12 in `.python-version`.

Each version folder is its own uv project with `pyproject.toml` and `uv.lock`; shared contracts come in as an editable local package (`agent-shared`, in `shared/`).

Settings live in one `.env` at the repo root, shared by every version: copy `.env.example` to `.env` once and fill in the keys and model IDs you use. Never commit `.env`.

```bash
cp .env.example .env          # once, at the repo root
cd 01-single-agent/pure-python
uv sync                       # create .venv and install the locked versions
uv run python agent.py C001
uv run pytest -q
```

Each version's README lists the one-time commands that create its project. Commit `pyproject.toml` and `uv.lock`; never commit `.venv` or `.env`.

### One environment per project

Every folder with a `pyproject.toml` has its own `.venv`, at whatever depth it sits (for example `tutorials/python-agents-3ways/3_langgraph`).

**Running code.** Use `uv run` from the project folder. It uses the `.venv` beside the nearest `pyproject.toml` and ignores any other activated environment; if one is active, it warns that `VIRTUAL_ENV` doesn't match. Run `deactivate` or open a new terminal to clear the warning. Avoid plain `python` and `pip`: they use whichever environment is active, which may belong to another project.

**VS Code.** VS Code uses a project's `.venv` only if the folder is listed under `python-envs.pythonProjects` in [.vscode/settings.json](.vscode/settings.json) (read by the Python Environments extension). That file is committed. After creating or removing a project, regenerate the list from the repo root:

```bash
uv run --no-project python scripts/sync_vscode_projects.py
```

The script finds every folder with a `pyproject.toml` (skipping `.venv`, `node_modules` and hidden folders), adds new projects, removes deleted ones and keeps any other settings in the file. Then in VS Code:

1. Run **Developer: Reload Window** (`Ctrl+Shift+P`).
2. Open the **Python** view in the sidebar. Each project appears under **Projects**; if one shows the wrong environment, select its `.venv` once.
3. "Import could not be resolved" warnings from Pylance usually mean the file's project isn't listed, or its `.venv` hasn't been created yet: run `uv sync` in that folder.

Keep `.vscode/settings.json` free of comments and trailing commas. VS Code accepts them, but the script reads the file as plain JSON and stops with a message rather than overwrite it.

```python
from agent_shared.contracts import ApplicantCase, Determination, Failure
from agent_shared import DATA_DIR
```

## Data and safety

All data is synthetic. No client, employer or partner material is included. Keys stay in gitignored `.env` files.

## License

MIT - see [LICENSE](LICENSE).
