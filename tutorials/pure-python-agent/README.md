# Pure-Python agent harness (step by step)

Based on Tech With Tim, "How to Build AI Agents in Pure Python": https://www.youtube.com/watch?v=H5o1P8RMiMw

Six small steps, each adding one idea to the previous one. No agent framework: the loop, tools, MCP and memory are written by hand.

| Step | File | Adds | Status | Pattern |
|---|---|---|---|---|
| 0 | `v0_chat.py` | One chat call, no tools | Adapted: OpenAI API, `.env` config | - |
| 1 | `v1_one_tool_call.py` | Tools, called once (no loop) | Adapted: Responses API, strict schemas | [02-tools](../../02-tools/) |
| 2 | `v2_agent_loop.py` | The agent loop: repeat until no more tool calls | Adapted: Responses API, strict schemas | [01-single-agent](../../01-single-agent/) |
| 3 | `v3_mcp_client.py` | MCP servers over stdio, tools merged in | Original (Chat Completions, Ollama) | [03-mcp-client](../../03-mcp-client/) |
| 4 | `v4_memory.py` | Long-term memory: `memory.md` in the prompt plus a `save_memory` tool | Original (Chat Completions, Ollama) | [07-context](../../07-context/) |
| 5 | `v5_harness.py` | Everything, plus a model registry (local, GPT, Claude), `mcp_servers.json`, slash commands | Original (Chat Completions, Ollama) | - |

## Setup (uv)

```bash
cd tutorials/pure-python-agent
uv sync
cp .env.example .env        # set OPENAI_API_KEY and OPENAI_MODEL; never commit .env
uv run python v2_agent_loop.py
```

- Steps 0-2 use the OpenAI API (`OPENAI_MODEL` must support the Responses API; step 0 uses Chat Completions).
- Steps 3-5 are still the original code: they call a local model through Ollama (`http://localhost:11434/v1`). Adapt them like steps 0-2, or install Ollama and pull the model named in the file.
- Steps 3 and 5 start MCP servers with `uvx` (`mcp-server-time`, `mcp-server-fetch`).

## Adapting steps 3-5 (same changes as 0-2)

1. Load `OPENAI_API_KEY` and `OPENAI_MODEL` from `.env` with `dotenv_values`.
2. Switch `chat.completions.create(messages=...)` to `responses.create(input=...)`.
3. Flatten tool schemas (`name`, `description`, `parameters` at the top level) and add `"strict": True` and `"additionalProperties": False`.
4. Read calls from `response.output` (`type == "function_call"`), carry `response.output` forward, and return results as `function_call_output` items.
5. In step 5, Ollama and Anthropic's OpenAI-compatible endpoint support Chat Completions only, so keep Chat Completions for those models or branch by provider.

## Files

- `workspace/` - sample files the agent can list, read and write
- `mcp_servers.json` - MCP servers started by step 5
- `memory.md` - created by steps 4-5; gitignored because it holds facts about the user
