# One agent

A minimal agent with two tools, tool limits, a turn cap and a typed output validated with Pydantic that fails loudly and escalates.

See also: [tutorials/pure-python-agent](../tutorials/pure-python-agent/), step 2, `v2_agent_loop.py` (the agent loop by hand).

## What it shows

- Agent loop: the model decides, your code runs tools
- Limits: tool allow/deny lists and a turn cap
- Contracts: validate output; on failure return status=failed with a reason

## Versions

| Folder | Approach | Status |
|---|---|---|
| [anthropic/](anthropic/) | Claude Agent SDK | Not started |
| [openai/](openai/) | OpenAI Agents SDK | Not started |
| [google/](google/) | Google Agent Development Kit (ADK) | Not started |
| [pure-python/](pure-python/) | No framework: the agent loop written by hand | Not started |
| [local-model/](local-model/) | Local model (for example via Ollama) | Not started |

## Comparison

| | anthropic | openai | google | pure-python | local-model |
|---|---|---|---|---|---|
| Lines of code | | | | | |
| What the framework handles | | | | | |
| Limits and guardrails | | | | | |
| Golden-case score | | | | | |
| Latency / cost per run | | | | | |

## Notes

-
