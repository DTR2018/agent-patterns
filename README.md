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

Shared synthetic data and contracts live in [shared/](shared/).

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

## Setup

Each version folder is self-contained with its own `requirements.txt` and `.env`.

```bash
cd 01-single-agent/anthropic
python -m venv .venv
source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env              # add your API key; never commit .env
```

## Data and safety

All data is synthetic. No client, employer or partner material is included. Keys stay in gitignored `.env` files.

## License

MIT - see [LICENSE](LICENSE).
