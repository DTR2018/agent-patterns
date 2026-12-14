# One agent

The simplest starting point: one model call with everything in the prompt, and a typed output validated with Pydantic that fails loudly. No tools and no loop; those start in [02-tools](../02-tools/).

See also: [tutorials/pure-python-agent](../tutorials/pure-python-agent/), step 0, `v0_chat.py` (one chat call).

## What it shows

- Context in the prompt: the policy manual and standards sent with every request
- Structured output: ask for JSON, validate it against the `Determination` contract
- Contracts: on a bad answer, return status=failed with a reason instead of half an answer

## Versions

| Folder | Approach | Status |
|---|---|---|
| [anthropic/](anthropic/) | Claude Messages API (`anthropic` SDK) | Not started |
| [openai/](openai/) | OpenAI Responses API (`openai` SDK) | Not started |
| [google/](google/) | Gemini API (`google-genai` SDK) | Not started |
| [pure-python/](pure-python/) | One chat call written by hand | Started |
| [langgraph/](langgraph/) | A one-node LangGraph graph | Not started |

## Comparison

| | anthropic | openai | google | pure-python | langgraph |
|---|---|---|---|---|---|
| Lines of code | | | | | |
| Structured output support | | | | | |
| Golden-case score | | | | | |
| Latency / cost per run | | | | | |

## Notes

-
