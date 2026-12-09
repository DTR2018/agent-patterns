# One agent

A minimal Claude Agent SDK agent: `@tool` functions served as an in-process MCP server, `allowed_tools`, `disallowed_tools`, `max_turns`, and a typed output validated with Pydantic that fails loudly and escalates.

## What it shows

- Agent loop: the model decides, your code runs tools
- Limits: tool allow/deny lists and a turn cap
- Contracts: validate output; on failure return status=failed with a reason

## Run

See the root README setup. Pattern code coming soon.

## Notes

-
