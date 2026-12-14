# Tool design

How the model chooses tools from their name, description and schema.

See also: [tutorials/pure-python-agent](../tutorials/pure-python-agent/), steps 1-2, `v1_one_tool_call.py` (tool schemas) and `v2_agent_loop.py` (the agent loop).

## What it shows

- One clear purpose per tool; description says when to use it and when not to
- Typed arguments and strict schemas
- Return only needed fields; structured errors instead of exceptions
- Plain code for rules (eligibility math), LLM only where judgement is needed
- The agent loop: builds on [01-single-agent](../01-single-agent/) by letting the model call tools and repeat until it answers, with an allow-list and a turn cap

## Versions

| Folder | Approach | Status |
|---|---|---|
| [anthropic/](anthropic/) | Claude Agent SDK | Not started |
| [openai/](openai/) | OpenAI Agents SDK | Not started |
| [google/](google/) | Google Agent Development Kit (ADK) | Not started |
| [pure-python/](pure-python/) | No framework: the agent loop and tool dispatch written by hand | Started |
| [langgraph/](langgraph/) | LangGraph with `@tool` and `ToolNode` | Not started |

## Comparison

| | anthropic | openai | google | pure-python | langgraph |
|---|---|---|---|---|---|
| Lines of code | | | | | |
| What the framework handles | | | | | |
| Limits and guardrails | | | | | |
| Golden-case score | | | | | |
| Latency / cost per run | | | | | |

## Notes

-
