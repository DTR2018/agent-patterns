# v5 - the harness: everything from v1-v4 in one program.
#   Pillar 1: MCP tools from the servers listed in mcp_servers.json
#   Pillar 2: long-term memory (memory.md plus save_memory)
#   Pillar 3: a model registry, switchable mid-conversation with /model
# Plus slash commands (/models, /tools, /memory, /quit), handled by our code,
# not the model. The same tools, memory and conversation work with any model.

import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI
from pydantic import BaseModel

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

ROOT = Path(__file__).parent
WORKSPACE = ROOT / "workspace"
MEMORY_FILE = ROOT / "memory.md"
MCP_CONFIG = ROOT / "mcp_servers.json"
# Unlike v0-v4, v5 uses load_dotenv, which copies .env into os.environ for
# this process only (nothing is set permanently).
load_dotenv(ROOT / ".env")


# ---------------------------------------------------------------------------
# Pillar 3: the model registry. Every entry is an OpenAI-compatible endpoint
# reached with the same client. "gpt" uses the Responses API; "local" (Ollama)
# and "claude" (Anthropic's compatible endpoint) use Chat Completions, the only
# API those endpoints support.
# ---------------------------------------------------------------------------

# Pydantic validates each entry: base_url and model are required strings.
# use_responses picks which API format run_agent uses for the model.
class ModelConfig(BaseModel):
    base_url: str
    api_key: str = "none"
    model: str
    use_responses: bool = False


MODELS: dict[str, ModelConfig] = {
    "local": ModelConfig(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        model="qwen3.5:4b",
    ),
    "local-small": ModelConfig(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        model="qwen3.5:2b",
    ),
    "gpt": ModelConfig(
        base_url="https://api.openai.com/v1",
        api_key=os.getenv("OPENAI_API_KEY", ""),
        model=os.getenv("OPENAI_MODEL") or "gpt-6.1-sol",
        use_responses=True,
    ),
    "claude": ModelConfig(
        # Anthropic's OpenAI-compatible endpoint - same client works.
        base_url="https://api.anthropic.com/v1/",
        api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        model=os.getenv("ANTHROPIC_MODEL") or "claude-sonnet-5-5",
    ),
}

# Start on GPT when an OpenAI key is set, otherwise on the free local model.
# /model changes this global at runtime.
model_name = "gpt" if MODELS["gpt"].api_key else "local"


# ---------------------------------------------------------------------------
# Pillar 2: memory. A markdown file in the prompt + a tool to append to it.
# ---------------------------------------------------------------------------

def load_memory() -> str:
    if MEMORY_FILE.is_file():
        return MEMORY_FILE.read_text(encoding="utf-8")
    return "(nothing saved yet)"


def save_memory(fact: str) -> str:
    with MEMORY_FILE.open("a", encoding="utf-8") as f:
        f.write(f"- {fact}\n")
    return f"saved: {fact}"


# ---------------------------------------------------------------------------
# Local tools (the ones we wrote by hand back in v1)
# ---------------------------------------------------------------------------

def list_files() -> str:
    return "\n".join(p.name for p in WORKSPACE.iterdir()) or "(empty)"


def read_file(filename: str) -> str:
    path = WORKSPACE / filename
    return path.read_text(encoding="utf-8") if path.is_file() else f"error: no {filename}"


def write_file(filename: str, content: str) -> str:
    (WORKSPACE / filename).write_text(content, encoding="utf-8")
    return f"wrote {filename}"


LOCAL_TOOLS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "save_memory": save_memory,
}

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
    {
        "type": "function",
        "name": "write_file",
        "description": "Write a file in the user's workspace folder.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["filename", "content"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "save_memory",
        "description": (
            "Save one short fact about the user to long-term memory. "
            "Use whenever you learn something lasting: their name, "
            "preferences, projects, recurring tasks."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {"fact": {"type": "string"}},
            "required": ["fact"],
            "additionalProperties": False,
        },
    },
]


# The system prompt says what the tools are for and tells the model to use
# them. Without that last instruction, models sometimes claim they can't see
# the user's files.
SYSTEM_PROMPT = """You are a helpful personal assistant running inside a \
custom harness. Be concise.

The user's workspace folder holds their personal files: notes, todo lists, \
ideas. You have tools to list, read, and write those files. Never claim you \
lack access to the user's files or tasks - use your tools to look.

Here is what you remember about the user from previous sessions:
{memory}

When you learn a new lasting fact about the user, save it with save_memory."""

# the running conversation - shared by every model we switch to. It keeps only
# user and assistant text, so tool items never cross between the two API formats.
messages = [{"role": "system", "content": SYSTEM_PROMPT.format(memory=load_memory())}]


# ---------------------------------------------------------------------------
# Pillar 1: MCP (same component we built in v3)
# ---------------------------------------------------------------------------

mcp_sessions: dict[str, ClientSession] = {}  # tool name -> its server session


async def connect_mcp(stack: AsyncExitStack):
    """Launch every server in mcp_servers.json and merge in its tools."""
    # Servers come from mcp_servers.json instead of being hard-coded, in the
    # "mcpServers" format other MCP clients use. A server that fails to start is
    # skipped, so one bad entry doesn't stop the harness.
    config = json.loads(MCP_CONFIG.read_text(encoding="utf-8"))
    for name, spec in config["mcpServers"].items():
        params = StdioServerParameters(command=spec["command"], args=spec["args"])
        try:
            read, write = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
        except Exception as e:
            print(f"  [mcp] '{name}' failed to start: {e}")
            continue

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
    # Local tools run directly; MCP tools go to the server that owns them. An
    # unknown name returns an error string the model can read.
    if name in LOCAL_TOOLS:
        return LOCAL_TOOLS[name](**args)
    if name in mcp_sessions:
        result = await mcp_sessions[name].call_tool(name, args)
        return "\n".join(c.text for c in result.content if hasattr(c, "text"))
    return f"error: unknown tool {name}"


# ---------------------------------------------------------------------------
# Agent loops for the two API formats
# ---------------------------------------------------------------------------

async def run_agent(user_message: str) -> str:
    cfg = MODELS[model_name]
    if not cfg.api_key:
        return f"Set the API key for '{model_name}' in .env before using it."

    # turn is a copy of the history plus the new question. Tool calls and results
    # are added to turn only, in whichever format this model's API uses. When the
    # turn ends, only the question and the final answer are saved to messages, so
    # the shared history is plain text that every model and API can read.
    user_item = {"role": "user", "content": user_message}
    turn = [*messages, user_item]
    # A new client for each question, pointed at the current model's endpoint.
    async with AsyncOpenAI(base_url=cfg.base_url, api_key=cfg.api_key) as client:
        if cfg.use_responses:
            answer = await run_responses(client, cfg.model, turn)
        else:
            answer = await run_chat_completions(client, cfg.model, turn)

    messages.extend([user_item, {"role": "assistant", "content": answer}])
    return answer


# The v2 agent loop, Responses API version (used for "gpt").
async def run_responses(client: AsyncOpenAI, model: str, turn: list) -> str:
    while True:
        response = await client.responses.create(
            model=model, input=turn, tools=TOOL_SCHEMAS
        )
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        turn.extend(response.output)
        for call in calls:
            args = json.loads(call.arguments)
            print(f"  [tool] {call.name}({args})")
            result = await call_tool(call.name, args)
            turn.append(
                {"type": "function_call_output", "call_id": call.call_id, "output": result}
            )


# The same loop, Chat Completions version (used for Ollama and Claude). The
# differences: tool schemas are nested under "function", tool calls are on
# message.tool_calls, and results go back as role "tool" messages.
async def run_chat_completions(client: AsyncOpenAI, model: str, turn: list) -> str:
    # Convert our Responses-style schemas to the Chat Completions format ("strict"
    # is left out here).
    tools = [
        {
            "type": "function",
            "function": {
                "name": schema["name"],
                "description": schema["description"],
                "parameters": schema["parameters"],
            },
        }
        for schema in TOOL_SCHEMAS
    ]
    while True:
        response = await client.chat.completions.create(
            model=model, messages=turn, tools=tools
        )
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content or ""

        turn.append(message)
        for call in message.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            print(f"  [tool] {call.function.name}({args})")
            result = await call_tool(call.function.name, args)
            turn.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )


# ---------------------------------------------------------------------------
# Slash commands
# ---------------------------------------------------------------------------

# Lines starting with "/" are handled by the harness and never sent to the
# model. That's how you switch models or inspect tools without spending
# tokens.
def handle_command(line: str) -> bool:
    """Returns True if the line was a command."""
    global model_name
    if not line.startswith("/"):
        return False
    cmd, _, arg = line.partition(" ")
    if cmd == "/models":
        for name, cfg in MODELS.items():
            marker = "*" if name == model_name else " "
            print(f" {marker} {name:<12} {cfg.model}  ({cfg.base_url})")
    elif cmd == "/model":
        if arg in MODELS:
            model_name = arg
            print(f"  switched to {arg} ({MODELS[arg].model})")
        else:
            print(f"  unknown model '{arg}' - try /models")
    elif cmd == "/tools":
        for schema in TOOL_SCHEMAS:
            origin = "local" if schema["name"] in LOCAL_TOOLS else "mcp"
            print(f"  [{origin}] {schema['name']}: {schema['description'][:60]}")
    elif cmd == "/memory":
        print(load_memory())
    elif cmd == "/quit":
        raise SystemExit
    else:
        print("  commands: /models /model <name> /tools /memory /quit")
    return True


async def main():
    async with AsyncExitStack() as stack:
        print("starting harness...")
        await connect_mcp(stack)
        print(
            f"\nharness ready - model: {model_name} "
            f"({MODELS[model_name].model}), "
            f"{len(TOOL_SCHEMAS)} tools, memory loaded"
        )
        print("type /models, /model <name>, /tools, /memory, or just talk\n")
        try:
            while True:
                # input() runs in a thread so the MCP connections stay alive while we wait.
                # Commands are handled here; everything else goes to the agent.
                line = (await asyncio.to_thread(input, "you: ")).strip()
                if not line or handle_command(line):
                    continue
                print("\nassistant:", await run_agent(line), "\n")
        except (EOFError, KeyboardInterrupt, SystemExit):
            print("\nbye!")


if __name__ == "__main__":
    asyncio.run(main())
