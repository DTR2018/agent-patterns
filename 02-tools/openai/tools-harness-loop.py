import json
import sys
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

# This file only executes one loop of chat with the assistant, but it uses the new Responses API with tool calls.#

# Load OpenAI API key and model from .env file
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside agent-harness.py.")

# Initialize OpenAI client
client = OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

WORKSPACE = Path(__file__).parent / "workspace"

# --- the actual tools: plain Python functions -------------------------------
def list_files() -> str:
    """List the files in the assistant's workspace folder."""
    return "\n".join(p.name for p in WORKSPACE.iterdir()) or "(empty)"


def read_file(filename: str) -> str:
    """Read a file from the workspace folder."""
    path = WORKSPACE / filename
    if not path.is_file():
        return f"error: no file named {filename}"
    return path.read_text(encoding="utf-8")


def write_file(filename: str, content: str) -> str:
    """Write (or overwrite) a file in the workspace folder."""
    (WORKSPACE / filename).write_text(content, encoding="utf-8")
    return f"wrote {filename}"

TOOLS = {"list_files": list_files, "read_file": read_file, "write_file": write_file}

# --- what the model sees: a JSON description of each tool -------------------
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
]

# --- the main chat loop - Updated to use the new Responses API with tool calls ----------------------
# --- agentic loop that can call tools and reason about the results
def run_agent(user_message: str) -> str:
    input_items = [
        {"role": "system", "content": "You are a helpful personal assistant."},
        {"role": "user", "content": user_message},
    ]

    while True:
        response = client.responses.create(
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
            result = TOOLS[call.name](**args)
            input_items.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": result,
                }
            )

if __name__ == "__main__":
    print(f"tool-harness-loop assistant ({MODEL}) - ctrl+c to quit")
    try:
        while True:
            question = input("\nyou: ")
            print("\nassistant:", run_agent(question))
    except (EOFError, KeyboardInterrupt):
        print("\nbye!")
