# RAG

Retrieval over the synthetic policy manual with citations to section numbers.

## What it shows

- Chunk by section headings with slight overlap; keep section metadata
- Hybrid retrieval (keyword + embeddings, local index)
- Grounding rule: answer only from retrieved sections, otherwise say so
- Separate retrieval misses from coverage gaps

## Versions

| Folder | Approach | Status |
|---|---|---|
| [anthropic/](anthropic/) | Claude Agent SDK | Not started |
| [openai/](openai/) | OpenAI Agents SDK | Not started |
| [google/](google/) | Google Agent Development Kit (ADK) | Not started |
| [from-scratch/](from-scratch/) | No framework: minimal RAG written by hand | Not started |

## Comparison

| | anthropic | openai | google | from-scratch |
|---|---|---|---|---|
| Lines of code | | | | |
| What the framework handles | | | | |
| Limits and guardrails | | | | |
| Golden-case score | | | | |
| Latency / cost per run | | | | |

## Notes

-
