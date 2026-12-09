# agent-patterns

Working examples of AI agent patterns: one agent, tools, MCP, RAG, multi-agent architectures, context engineering and evals.
Each pattern is small, runnable and built on one synthetic use case, so the patterns can be compared side by side.

Primary implementation: Claude Agent SDK. Some patterns add OpenAI Agents SDK or Google ADK versions in `openai/` or `google/` subfolders.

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

## Principles

- Start with the simplest option that passes the golden cases; add complexity only when the evals show it is needed.
- Keep contracts, golden cases and controls outside the framework so they survive a framework change.
- Rules that must hold go in code (hooks, permissions, validation), not only in prompts.
- Change one thing at a time and rerun the same cases.

## Setup

Each folder is self-contained with its own `requirements.txt` and `.env.example`.

```bash
cd 01-single-agent
python -m venv .venv
source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env              # add your API key; never commit .env
```

## Data and safety

All data is synthetic. No client, employer or partner material is included. Keys stay in gitignored `.env` files.

## License

MIT - see [LICENSE](LICENSE).
