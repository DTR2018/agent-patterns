# v3 - an MCP client.
# The same agent loop as v2, but tools can now come from MCP servers: separate
# programs that publish tools over the Model Context Protocol. We start each
# server as a subprocess, talk to it over stdin/stdout (the "stdio"
# transport), ask for its tool list, and add those tools to TOOL_SCHEMAS.
# The model can't tell local tools from MCP tools; only call_tool knows.
# The MCP library is async, so this file uses asyncio and AsyncOpenAI.

import asyncio
import json
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import dotenv_values
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

# Load OpenAI API key and model from .env file
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

# Initialize OpenAI client
client = AsyncOpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

WORKSPACE = Path(__file__).parent / "workspace"

# Each server is just a command to launch, the same idea as the MCP config in
# Claude Code. uvx downloads and runs the package on first use:
#   time  - the current time and time-zone conversion
#   fetch - downloads a web page and returns it as text (markdown)
MCP_SERVERS = {
    "time": StdioServerParameters(command="uvx", args=["mcp-server-time"]),
    "fetch": StdioServerParameters(command="uvx", args=["mcp-server-fetch"]),
}

# --- our own local tools: list and read from v2 (write_file left out) -------
def list_files() -> str:
    return "\n".join(p.name for p in WORKSPACE.iterdir()) or "(empty)"


def read_file(filename: str) -> str:
    path = WORKSPACE / filename
    return path.read_text(encoding="utf-8") if path.is_file() else f"error: no {filename}"

LOCAL_TOOLS = {"list_files": list_files, "read_file": read_file}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "list_files",
        "description": "List the files in the user's workspace folder.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "read_file",
        "description": "Read one file from the user's workspace folder.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
            "additionalProperties": False,
        },
    },
]

# --- NEW: the MCP component -------------------------------------------------
# which MCP server owns each remote tool (tool name -> live session)
mcp_sessions: dict[str, ClientSession] = {}

async def connect_mcp(stack: AsyncExitStack):
    """Launch each MCP server and merge its tools into TOOL_SCHEMAS."""
    for name, params in MCP_SERVERS.items():
        # stdio_client starts the server process and gives us its read and write
        # streams. ClientSession speaks MCP over them; initialize() is the handshake.
        # Both go on the exit stack, so they shut down cleanly when main() ends.
        read, write = await stack.enter_async_context(stdio_client(params))
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()

        # Ask the server for its tools, then convert each one to the Responses API
        # tool format. Remember which session owns each tool, so call_tool knows
        # where to send the request. (If two servers used the same tool name, the
        # last one would win.)
        tools = (await session.list_tools()).tools
        for tool in tools:
            mcp_sessions[tool.name] = session
            TOOL_SCHEMAS.append(
                {
                    "type": "function",
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                    # MCP servers write their own schemas, which usually don't meet
                    # strict mode's rules (every property required, no extra keys).
                    "strict": False,
                }
            )
        print(f"  [mcp] connected '{name}': {[t.name for t in tools]}")


async def call_tool(name: str, args: dict) -> str:
    """Run a tool - ours directly, or an MCP server's over the protocol."""
    if name in LOCAL_TOOLS:
        return LOCAL_TOOLS[name](**args)
    # MCP results are a list of content blocks (text, images and so on). Keep
    # only the text blocks and join them into one string for the model.
    result = await mcp_sessions[name].call_tool(name, args)
    return "\n".join(c.text for c in result.content if hasattr(c, "text"))


# --- the agent loop, unchanged from v2 (just async now) ---------------------
async def run_agent(user_message: str) -> str:
    input_items = [
        {"role": "system", "content": "You are a helpful personal assistant."},
        {"role": "user", "content": user_message},
    ]

    while True:
        response = await client.responses.create(
            model=MODEL, input=input_items, tools=TOOL_SCHEMAS
        )

        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text or ""

        # Carry forward the function calls and any reasoning items.
        input_items.extend(response.output)
        for call in calls:
            args = json.loads(call.arguments)
            print(f"  [tool] {call.name}({args})")
            # One dispatch point for both kinds of tool.
            result = await call_tool(call.name, args)
            input_items.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": result,
                }
            )


async def main():
    # The exit stack owns every server process and session opened in
    # connect_mcp, and closes them all when the block ends.
    async with AsyncExitStack() as stack:
        await connect_mcp(stack)
        print(f"\nv3 assistant ({MODEL}) with {len(TOOL_SCHEMAS)} tools - ctrl+c to quit")
        try:
            while True:
                # input() blocks, so run it in a thread to keep the event loop (and the MCP
                # connections) responsive while we wait.
                question = await asyncio.to_thread(input, "\nyou: ")
                print("\nassistant:", await run_agent(question))
        except (EOFError, KeyboardInterrupt):
            print("\nbye!")


if __name__ == "__main__":
    asyncio.run(main())
