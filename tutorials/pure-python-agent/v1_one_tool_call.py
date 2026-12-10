import json
import sys
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

# v1 - tools, called once.
# The model can now ask us to run a Python function (a "tool"). The flow is:
#   1. send the question plus a description of each tool
#   2. the model either answers, or returns one or more function_call items
#   3. we run those functions ourselves and send the results back
#   4. the model writes a final answer from the results
# The model never runs code; it only asks. Our code decides what actually runs.
# There is no loop yet: if the answer needs a second round of tools, v1 can't
# do it (v2 fixes that). This step also switches to the Responses API.

# Load OpenAI API key and model from .env file
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

# Initialize OpenAI client
client = OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

# The only folder the tools work in. Keeping tools inside one folder limits
# what a bad or confused tool call can do. Note that read_file doesn't block
# names like "../notes.txt"; a real harness would check that the resolved
# path stays inside WORKSPACE.
WORKSPACE = Path(__file__).parent / "workspace"

# --- the actual tools: plain Python functions -------------------------------
# Tools are ordinary functions that return a string. The string is what the
# model reads, so errors are returned as text (not raised), and the model can
# react to them - for example, by listing the files and trying another name.
def list_files() -> str:
    """List the files in the assistant's workspace folder."""
    return "\n".join(p.name for p in WORKSPACE.iterdir()) or "(empty)"


def read_file(filename: str) -> str:
    """Read a file from the workspace folder."""
    path = WORKSPACE / filename
    if not path.is_file():
        return f"error: no file named {filename}"
    return path.read_text(encoding="utf-8")

# Name -> function lookup. When the model asks for "read_file", we call
# TOOLS["read_file"]. Only the functions in this dict can ever run.
TOOLS = {"list_files": list_files, "read_file": read_file}

# --- what the model sees: a JSON description of each tool -------------------
# The model never sees the Python code, only these descriptions. Each name
# must match a key in TOOLS. The description is how the model decides when to
# use the tool, so write it like a short instruction.
# "strict": True makes the API guarantee the arguments match the schema.
# Strict mode requires every property to be listed in "required" and
# "additionalProperties": False, even when there are no parameters.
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

# --- one tool round, then a final answer (tool_choice="none" stops more calls) ---
def chat(user_message: str) -> str:
    # input_items is the conversation the model sees. In the Responses API it
    # holds messages (role and content) and, later, tool call and result items.
    input_items = [
        {"role": "system", "content": "You are a helpful personal assistant."},
        {"role": "user", "content": user_message},
    ]

    # First call: the model sees the tools and may ask to use some of them.
    response = client.responses.create(
        model=MODEL, input=input_items, tools=TOOL_SCHEMAS
    )

    # response.output is a list of items: messages, reasoning, and function_call
    # items. Pick out the tool requests. No requests means the model answered
    # directly, so we're done.
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        return response.output_text

    # Add the model's output (its function_call items and any reasoning) to the
    # conversation, so the next request shows what it asked for.
    input_items.extend(response.output)

    # Run each requested tool. The arguments arrive as a JSON string; parse them
    # and pass the values as keyword arguments. Each result goes back as a
    # function_call_output item with the same call_id, which is how the model
    # matches a result to its request. The model can ask for several tools at
    # once.
    for call in calls:
        args = json.loads(call.arguments)
        print(f"  [tool] {call.name}({args})")
        result = TOOLS[call.name](**args)
        input_items.append(
            {"type": "function_call_output", "call_id": call.call_id, "output": result}
        )

    # Second call: the model reads the tool results and answers.
    # tool_choice="none" forbids more tool calls, because v1 has no loop to
    # handle them.
    final = client.responses.create(
        model=MODEL, input=input_items, tools=TOOL_SCHEMAS, tool_choice="none"
    )
    return final.output_text


if __name__ == "__main__":
    print(f"v1 assistant ({MODEL}) - ctrl+c to quit")
    try:
        while True:
            question = input("\nyou: ")
            print("\nassistant:", chat(question))
    except (EOFError, KeyboardInterrupt):
        print("\nbye!")
