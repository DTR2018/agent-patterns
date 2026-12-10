# v4 - memory.
# Two kinds of memory are added:
#   - short-term: the conversation history now persists across questions
#     (input_items is created once in the main block, not per question)
#   - long-term: facts saved to memory.md survive restarts. The file is read
#     into the system prompt at startup, and the model adds to it with the
#     save_memory tool.
# Memory here is just text in the prompt; there is no database or search.
# MCP is left out to keep this step small; v5 puts everything together.

import json
import sys
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

# Load OpenAI API key and model from .env file
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

# Initialize OpenAI client
client = OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

WORKSPACE = Path(__file__).parent / "workspace"
MEMORY_FILE = Path(__file__).parent / "memory.md"


# --- memory: a markdown file, that's it -------------------------------------
# memory.md is gitignored because it holds facts about the user. Everything
# in it is sent to the model with every request.

def load_memory() -> str:
    if MEMORY_FILE.is_file():
        return MEMORY_FILE.read_text(encoding="utf-8")
    return "(nothing saved yet)"


def save_memory(fact: str) -> str:
    """Append one fact about the user to long-term memory."""
    with MEMORY_FILE.open("a", encoding="utf-8") as f:
        f.write(f"- {fact}\n")
    return f"saved: {fact}"


# --- tools ------------------------------------------------------------------

def list_files() -> str:
    return "\n".join(p.name for p in WORKSPACE.iterdir()) or "(empty)"


def read_file(filename: str) -> str:
    path = WORKSPACE / filename
    return path.read_text(encoding="utf-8") if path.is_file() else f"error: no {filename}"


TOOLS = {"list_files": list_files, "read_file": read_file, "save_memory": save_memory}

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
        "name": "save_memory",
        "description": (
            "Save one short fact about the user to long-term memory. "
            "Use whenever you learn something worth remembering: their "
            "name, preferences, projects, recurring tasks."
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


# memory.md is pasted into the system prompt once, at startup. Facts saved
# during this session go to the file, but they won't appear in the prompt
# until the next run (the model still sees them in this conversation, as its
# own save_memory calls).
SYSTEM_PROMPT = """You are a helpful personal assistant.

Here is what you remember about the user from previous sessions:
{memory}

When you learn a new lasting fact about the user, save it with save_memory."""


# run_agent now takes the shared history instead of building its own, and
# adds to it in place, so each question sees the earlier ones.
def run_agent(input_items: list) -> str:
    while True:
        response = client.responses.create(
            model=MODEL, input=input_items, tools=TOOL_SCHEMAS
        )

        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            # Keep the answer in the history so the next turn can see it.
            input_items.extend(response.output)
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
    # Created once, so the history persists across questions. The system prompt
    # is built here, with whatever memory.md held at startup. The history grows
    # without limit; long sessions would need trimming or summarizing.
    input_items = [
        {"role": "system", "content": SYSTEM_PROMPT.format(memory=load_memory())}
    ]
    print(f"v4 assistant ({MODEL}) - memory loaded - ctrl+c to quit")
    try:
        while True:
            input_items.append({"role": "user", "content": input("\nyou: ")})
            print("\nassistant:", run_agent(input_items))
    except (EOFError, KeyboardInterrupt):
        print("\nbye!")
