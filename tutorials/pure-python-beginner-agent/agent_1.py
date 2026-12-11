"""
agent_1.py - The first real agent: a model that can use one tool.

An "agent" is a model that can take actions, not just reply with text. Here
the action is reading a file. The pattern is:

    1. Send the conversation, plus a description of the tools, to the model.
    2. The model either answers normally, or asks us to run a tool.
    3. If it asked for a tool, WE run the Python function ourselves and send
       the result back.
    4. Repeat until the model answers without asking for a tool.

The model never runs code itself. It only asks, and this script decides
whether and how to do it. That loop (steps 1-4) is the heart of every agent.

This version asks one fixed question (no typing), then exits.
Run it with:  uv run python agent_1.py
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import json  # standard library: converts JSON text <-> Python dicts/lists
import sys  # standard library: used for sys.exit()
from pathlib import Path  # standard library: file path handling

from dotenv import dotenv_values  # third-party: reads the .env file
from openai import OpenAI  # third-party: the OpenAI SDK

# ---------------------------------------------------------------------------
# Configuration and client (same as agent_0.py - see that file for details)
# ---------------------------------------------------------------------------
# Read .env from the same folder as this script into a dictionary.
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")

# Stop with a helpful message if either setting is missing.
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

# The object that talks to the OpenAI API (keyword argument required).
client = OpenAI(api_key=api_key)

# ---------------------------------------------------------------------------
# The tool: a plain Python function
# ---------------------------------------------------------------------------
# There is nothing special about this function - the model can't call it
# directly. Our loop below calls it when the model asks.
def read_file(path):
    # `try` runs the code inside; if an error listed in `except` happens,
    # Python jumps to the `except` block instead of crashing.
    try:
        # open() opens the file. "r" = read mode; encoding="utf-8" tells
        # Python how to turn the file's bytes into text.
        # `with ... as f:` automatically closes the file when the block ends,
        # even if an error happens.
        with open(path, "r", encoding="utf-8") as f:
            return f.read()  # the whole file as one string
    except FileNotFoundError:
        # Instead of crashing, return the problem as text. The model receives
        # this message and can tell the user the file doesn't exist.
        # f"..." is an f-string: {path} is replaced with the variable's value.
        return f"File {path} not found"

# ---------------------------------------------------------------------------
# The tool schema: describing the tool to the model
# ---------------------------------------------------------------------------
# The model can't read our Python code, so we describe each tool in a format
# it understands (JSON Schema). The model uses the name and descriptions to
# decide WHEN to use the tool and WHAT arguments to pass, so clear
# descriptions matter.
#
# This is the Responses API format: "name", "description" and "parameters"
# sit at the top level. (The older Chat Completions API nests them inside a
# "function" key - that format is rejected here.)
TOOL_SCHEMAS = [  # a list, because an agent can have many tools
    {
        "type": "function",  # this tool is a function we run
        "name": "read_file",  # must match what our loop expects
        "description": "Read a text file and return its contents.",
        "parameters": {  # the arguments, described with JSON Schema
            "type": "object",  # arguments arrive as one object: {"path": ...}
            "properties": {  # each argument and its type
                "path": {
                    "type": "string",
                    "description": "Path of the file to read",
                },
            },
            "required": ["path"],  # the model must always supply "path"
        },
    },
]

# ---------------------------------------------------------------------------
# Conversation history, starting with one hardcoded question
# ---------------------------------------------------------------------------
# The model can only answer this by reading the file, so it should ask to use
# read_file. (Relative paths like "notes.txt" are looked up in the folder you
# run the script FROM, not the folder the script is in.)
messages = [
    {
        "role": "user",
        "content": "What is inside notes.txt? Summarize it in one line.",
    },
]

# ---------------------------------------------------------------------------
# The agent loop
# ---------------------------------------------------------------------------
# Each pass through this loop is one round trip to the model. A typical run:
#   pass 1: model asks to call read_file("notes.txt")  -> we run it
#   pass 2: model reads the result and answers          -> we print and stop
while True:
    # Send the history AND the tool descriptions. tools=... is what lets the
    # model ask for a tool; without it the model can only reply with text.
    response = client.responses.create(
        model=MODEL,
        input=messages,
        tools=TOOL_SCHEMAS,
    )

    # response.output is a LIST of items the model produced. Item types include:
    #   "message"        - normal text for the user
    #   "function_call"  - a request to run one of our tools
    #   "reasoning"      - the model's internal reasoning (reasoning models only)
    # We add ALL of them to the history. The API needs to see its own earlier
    # function calls (and reasoning) next to the results we send back.
    # `+=` on a list adds every item from the other list (like .extend()).
    # These items are SDK objects, not dicts - the SDK converts them for us.
    messages += response.output

    # A "list comprehension": build a new list containing only the items
    # whose type is "function_call". It's a compact way of writing:
    #     tool_calls = []
    #     for item in response.output:
    #         if item.type == "function_call":
    #             tool_calls.append(item)
    tool_calls = [item
        for item in response.output
            if item.type == "function_call"
    ]

    # No tool calls means the model is done and gave us a normal answer
    # (An empty list counts as False, so `not tool_calls` is True when empty.)
    if not tool_calls:
        print(response.output_text)
        break  # leave the loop; the program ends

    # The model may ask for several tools at once, so handle each one.
    for tool_call in tool_calls:
        # The model sends arguments as a JSON *string*, e.g. '{"path": "notes.txt"}'.
        # json.loads() turns that string into a Python dict: {"path": "notes.txt"}.
        args = json.loads(tool_call.arguments)
        print(f"Model wants to run: read_file({args})")

        # `**args` unpacks the dict into keyword arguments, so this is the
        # same as writing read_file(path="notes.txt").
        result = read_file(**args)

        # Send the result back to the model. In the Responses API a tool
        # result is its own item type, "function_call_output" (there is no
        # "tool" role like in Chat Completions).
        # call_id links this result to the request it answers. Use call_id
        # ("call_..."), NOT tool_call.id ("fc_..."), which is the item's own ID.
        messages.append(
            {
                "type": "function_call_output",
                "call_id": tool_call.call_id,
                "output": result,
            }
        )

    # Debug output: show the whole history so you can see how it grows.
    # It mixes dicts (what we added) and SDK objects (what the model returned).
    # The loop now goes back to the top and sends everything to the model again.
    print(messages)
