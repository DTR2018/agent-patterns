# Pure-Python agent harness (step by step)

Based on Tech With Tim, "How to Build AI Agents in Pure Python": https://www.youtube.com/watch?v=H5o1P8RMiMw

Six small steps, each adding one idea to the previous one. No agent framework: the loop, tools, MCP and memory are written by hand.

| Step | File | Adds | API | Pattern |
|---|---|---|---|---|
| 0 | `v0_chat.py` | One chat call, no tools | Chat Completions | - |
| 1 | `v1_one_tool_call.py` | Tools, called once (no loop) | Responses | [02-tools](../../02-tools/) |
| 2 | `v2_agent_loop.py` | The agent loop: repeat until no more tool calls | Responses | [01-single-agent](../../01-single-agent/) |
| 3 | `v3_mcp_client.py` | MCP servers over stdio, tools merged in | Responses | [03-mcp-client](../../03-mcp-client/) |
| 4 | `v4_memory.py` | Long-term memory: `memory.md` in the prompt plus a `save_memory` tool | Responses | [07-context](../../07-context/) |
| 5 | `v5_harness.py` | Everything, plus a model registry (GPT, local, Claude), `mcp_servers.json`, slash commands | Responses for `gpt`; Chat Completions for `local` and `claude` | - |

## Setup (uv)

```bash
cd tutorials/pure-python-agent
uv init --bare --name pure-python-agent
uv add mcp openai pydantic python-dotenv
uv sync
cp .env.example .env        # set OPENAI_API_KEY and OPENAI_MODEL; never commit .env
uv run python v2_agent_loop.py
```

`uv init` creates `pyproject.toml` and `uv add` records the packages in it and in `uv.lock`. If the folder already has a `pyproject.toml` (for example after cloning this repo), `uv init` stops with an error saying `pyproject.toml` already exists. That is expected: skip it and carry on with `uv add` and `uv sync`.

- `OPENAI_MODEL` must support the Responses API.
- Steps 3 and 5 start MCP servers with `uvx` (`mcp-server-time`, `mcp-server-fetch`).
- Step 5 starts on `gpt` when `OPENAI_API_KEY` is set. Switch with `/model local` (needs Ollama running at `http://localhost:11434` with the model pulled) or `/model claude` (needs `ANTHROPIC_API_KEY`; `ANTHROPIC_MODEL` is optional).
- `memory.md` (step 4 and 5) is created on first save and is gitignored.

## Changes from the original

1. Settings come from `.env` (`dotenv_values` in steps 0-4, `load_dotenv` in step 5) instead of hard-coded values.
2. Steps 1-4 use the Responses API: `responses.create(input=...)`, calls read from `response.output` (`type == "function_call"`), results returned as `function_call_output` items.
3. Local tool schemas are flat (`name`, `description`, `parameters` at the top level) with `"strict": True` and `"additionalProperties": False`.
4. MCP tool schemas use `"strict": False`, because servers' own schemas usually don't meet strict mode's rules.
5. Step 5 branches by model: Responses for `gpt`, Chat Completions for Ollama and Anthropic's OpenAI-compatible endpoint, which support only that API. The shared history keeps only user and assistant text so models can be switched mid-conversation.

## Files

- `workspace/` - sample files the agent can list, read and write
- `mcp_servers.json` - MCP servers started by step 5
- `memory.md` - created by steps 4-5; gitignored because it holds facts about the user
