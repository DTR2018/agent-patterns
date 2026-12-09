# Tool design

How the model chooses tools from their name, description and schema.

## What it shows

- One clear purpose per tool; description says when to use it and when not to
- Typed arguments and strict schemas
- Return only needed fields; structured errors instead of exceptions
- Plain code for rules (eligibility math), LLM only where judgement is needed

## Versions

| Folder | Approach | Status |
|---|---|---|
| [anthropic/](anthropic/) | Claude Agent SDK | Not started |
| [openai/](openai/) | OpenAI Agents SDK | Not started |
| [google/](google/) | Google Agent Development Kit (ADK) | Not started |

## Comparison

| | anthropic | openai | google |
|---|---|---|---|
| Lines of code | | | |
| What the framework handles | | | |
| Limits and guardrails | | | |
| Golden-case score | | | |
| Latency / cost per run | | | |

## Notes

-
