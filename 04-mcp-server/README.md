# Build MCP

A Python MCP server (Streamable HTTP) exposing the eligibility tools, tested with the MCP Inspector.

## What it shows

- Server accepts only tokens issued for it; never pass the client token downstream
- Pin and review servers like any dependency
- Test valid and invalid inputs in the Inspector

## Layout

Vendor-neutral: one server in `server/`. Each vendor connects to it in [03-mcp-client](../03-mcp-client/).

## Notes

-
