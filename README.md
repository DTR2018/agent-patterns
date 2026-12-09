# agent-patterns

Working examples of AI agent patterns: one agent, tools, MCP, RAG, multi-agent architectures, context engineering and evals.
Each pattern is small, runnable and built on one synthetic use case, so the patterns can be compared side by side.

Each pattern is built in several versions side by side: `anthropic/` (Claude Agent SDK), `openai/` (OpenAI Agents SDK), `google/` (Google ADK), and vendor-neutral variants such as `pure-python/`, `local-model/` and `from-scratch/`.

## Use case

A **benefits eligibility assistant** on synthetic data: answer eligibility questions from a policy manual with citations, run a deterministic eligibility calculation as a tool, return a typed determination, and flag cases for human review.

## Patterns

| Folder | Pattern | What it shows |
|---|---|---|
| [01-single-agent](01-single-agent/) | One agent | Agent loop, tool limits, turn cap, typed output that fails loudly |
| [02-tools](02-tools/) | Tool design | Clear descriptions, strict schemas, structured errors, plain code vs LLM step |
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
  anthropic/     Claude Agent SDK
  openai/        OpenAI Agents SDK
  google/        Google ADK
  pure-python/   no framework
  local-model/   local model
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

```bash
cd 01-single-agent/anthropic
uv sync                       # create .venv and install the locked versions
cp ../../.env.example .env    # add your key; never commit .env
uv run python main.py
uv run pytest -q
```

Each version's README lists the one-time commands that create its project. Commit `pyproject.toml` and `uv.lock`; never commit `.venv` or `.env`.

```python
from agent_shared.contracts import ApplicantCase, Determination, Failure
from agent_shared import DATA_DIR
```

## Data and safety

All data is synthetic. No client, employer or partner material is included. Keys stay in gitignored `.env` files.

## License

MIT - see [LICENSE](LICENSE).
