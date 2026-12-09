# Multi-agent architectures

The same eligibility task in three architectures, compared on golden cases, turns, latency and cost.

## What it shows

- `sequential/`: classify -> retrieve -> assess
- `router/`: route by request type to specialized agents
- `orchestrator/`: a main agent with subagents as tools
- Subagents keep control; handoffs pass it - note the difference

## Layout

Architecture first, then vendor: `sequential/anthropic/`, `router/openai/` and so on.

## Architecture comparison

| | sequential | router | orchestrator |
|---|---|---|---|
| Golden-case score | | | |
| Turns per case | | | |
| Latency / cost per run | | | |
| When to use | | | |

## Notes

-
