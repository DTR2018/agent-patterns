"""
agent_2.py - A mini coding agent with four tools and a chat loop.

This combines the previous two steps:
  - the chat loop from agent_0.py (you type, it answers, history is kept)
  - the tool-calling loop from agent_1.py (model asks, we run the tool)

and scales it up to several tools: listing, reading and writing files, and
running shell commands (each command needs your approval first).

The code is organised into functions:
  - one Python function per tool
  - run_tool()  : runs whichever tool the model asked for
  - run_agent() : the agent loop for ONE user message (may call many tools)
  - main()      : the chat loop that reads your messages

Run it with:  uv run python agent_2.py
Type "exit" or "quit" to stop.
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import json  # convert the model's JSON argument strings into Python dicts
import os  # operating-system helpers; used here to list a directory
import subprocess  # run shell commands from Python
import sys  # sys.exit()
from pathlib import Path  # file path handling

from dotenv import dotenv_values  # read the .env file
from openai import OpenAI  # the OpenAI SDK

# ---------------------------------------------------------------------------
# Configuration and client (same as agent_0.py - see that file for details)
# ---------------------------------------------------------------------------
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

client = OpenAI(api_key=api_key)

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------
# Instructions that shape the model's behaviour for the whole conversation:
# its role, what it can do, and how to finish. main() puts this at the start
# of the history as a "system" message.
# Triple quotes """...""" make a string that can span several lines.
SYSTEM_PROMPT = """You are a coding agent running in the user's terminal.
You can list files, read files, write files, and run shell commands.
Use your tools to complete the user's task, then briefly summarize what you did.
The working directory is the folder the user launched you from."""

# ---------------------------------------------------------------------------
# The tools: plain Python functions
# ---------------------------------------------------------------------------
# Each one takes simple arguments and returns a STRING, because the result is
# sent back to the model as text.
#
# Unlike agent_1.py, these functions don't catch their own errors (e.g. a
# missing file). run_tool() below catches any error for all of them in one
# place and reports it to the model.

def list_files(path="."):
    # path="." is a default value: if the model doesn't pass a path, use "."
    # which means "the current directory".
    entries = []
    # os.scandir() goes through each item in the directory. Each `entry` has
    # a .name and methods like .is_dir().
    for entry in os.scandir(path):
        # Add "/" to folder names so the model can tell folders from files.
        # `A if condition else B` is Python's one-line if/else.
        entries.append(entry.name + ("/" if entry.is_dir() else ""))
    # sorted() puts the names in alphabetical order; "\n".join() glues them
    # into one string with one name per line.
    # If the folder is empty, join() returns "" (which counts as False), so
    # `or` falls through to "(empty directory)".
    return "\n".join(sorted(entries)) or "(empty directory)"


def read_file(path):
    # Read the whole file as text. `with` closes the file automatically.
    # If the file doesn't exist, open() raises FileNotFoundError, which
    # run_tool() catches.
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_file(path, content):
    # "w" = write mode: creates the file, or REPLACES everything in it if it
    # already exists. (It does not create missing folders.)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    # Return a short confirmation so the model knows it worked.
    # len(content) is the number of characters written.
    return f"Saved {path} ({len(content)} characters)"


def run_command(command):
    # Safety check: the model can ask for ANY shell command, so a human must
    # approve each one. "[y/N]" is a convention meaning the default is No.
    answer = input(f"  Run '{command}'? [y/N] ")
    if answer.strip().lower() != "y":
        # Tell the model it was declined, so it can try another approach.
        return "The user declined to run this command."
    # subprocess.run() runs the command and waits for it to finish:
    #   shell=True          - run it through the system shell, so things like
    #                         pipes (|) and && work
    #   capture_output=True - collect what the command prints, instead of
    #                         showing it in your terminal
    #   text=True           - give us that output as strings, not bytes
    #   timeout=120         - give up after 120 seconds (raises an error,
    #                         which run_tool() catches)
    result = subprocess.run(
        command, shell=True, capture_output=True, text=True, timeout=120
    )
    # stdout is normal output, stderr is error output. Send the model both,
    # so it can see error messages and fix its approach.
    output = (result.stdout + result.stderr).strip()
    # Some commands print nothing. Report the exit code instead
    # (0 usually means success; anything else usually means failure).
    return output or f"(no output, exit code {result.returncode})"

# ---------------------------------------------------------------------------
# Tool lookup table
# ---------------------------------------------------------------------------
# A dictionary that maps each tool's NAME (a string the model sends us) to the
# actual Python FUNCTION. Note there are no () after the function names: we
# are storing the functions themselves, not calling them.
# This lets run_tool() call any tool with TOOLS[name](...) instead of a long
# chain of if/elif statements. Adding a tool = add a function, an entry here,
# and a schema below.
TOOLS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
}

# ---------------------------------------------------------------------------
# Tool schemas: describing the tools to the model
# ---------------------------------------------------------------------------
# Responses API tool format: name, description and parameters sit at the
# top level of each schema (no nested "function" key).
#
# Each schema must match its Python function: the "name" must be a key in
# TOOLS, and the "properties" must match the function's parameter names,
# because the arguments are passed straight in with **args.
TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "list_files",
        "description": "List the files and folders in a directory. Folder names end with '/'.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Directory to list. Defaults to the current directory ('.').",
                },
            },
            # Empty: "path" is optional, because list_files() has a default.
            "required": [],
        },
    },
    {
        "type": "function",
        "name": "read_file",
        "description": "Read a text file and return its contents.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path of the file to read.",
                },
            },
            "required": ["path"],
        },
    },
    {
        "type": "function",
        "name": "write_file",
        "description": "Write text to a file, creating it or replacing its existing contents.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path of the file to write.",
                },
                "content": {
                    "type": "string",
                    "description": "The full text to write to the file.",
                },
            },
            # Two arguments, both required.
            "required": ["path", "content"],
        },
    },
    {
        "type": "function",
        "name": "run_command",
        # Strings inside ( ) next to each other are joined into one string,
        # a common way to split a long string across lines.
        # Mentioning approval here means the model won't be surprised when
        # the user declines a command.
        "description": (
            "Run a shell command in the working directory and return its output. "
            "The user must approve each command before it runs."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The shell command to run.",
                },
            },
            "required": ["command"],
        },
    },
]

# ---------------------------------------------------------------------------
# run_tool(): run one tool call and return its result as a string
# ---------------------------------------------------------------------------
def run_tool(tool_call):
    # In the Responses API, name and arguments sit directly on the tool call.
    name = tool_call.name  # e.g. "read_file"
    # Arguments arrive as a JSON string; turn it into a dict.
    # NOTE: this line is outside the `try`, so badly formed JSON from the
    # model would crash the program instead of being reported back.
    args = json.loads(tool_call.arguments)
    # Show what's happening, so you can watch the agent work.
    print(f"  tool: {name}({args})")
    try:
        # TOOLS[name] looks up the function, and (**args) calls it with the
        # dict unpacked as keyword arguments. For example, with
        # name="write_file" and args={"path": "a.txt", "content": "hi"}, this
        # runs write_file(path="a.txt", content="hi").
        # str() makes sure we always send text back.
        return str(TOOLS[name](**args))
    except Exception as error:
        # Catch ANY error: a missing file, an unknown tool name (KeyError),
        # wrong arguments (TypeError), a command timeout, etc.
        # Instead of crashing, return the error as text. The model sees it and
        # can try something else - this is how agents recover from mistakes.
        # (Ruff warns about catching every Exception - BLE001 - but here it's
        # deliberate.)
        return f"Error: {error}"

# ---------------------------------------------------------------------------
# run_agent(): the agent loop for one user message
# ---------------------------------------------------------------------------
# Keeps calling the model, and running the tools it asks for, until the model
# gives a final text answer. Then it returns that answer.
#
# `messages` is the SAME list object that main() owns. Changing it here
# (with += and .append) changes it for main() too, so the full history -
# including tool calls and results - is kept for the next user message.
def run_agent(messages):
    while True:
        # Send the history and the tool descriptions to the model.
        response = client.responses.create(
            model=MODEL,
            input=messages,
            tools=TOOL_SCHEMAS,
        )
        # Add everything the model produced (text, function calls, reasoning)
        # to the history. See agent_1.py for why all of it is needed.
        messages += response.output

        # Keep only the items where the model asked to run a tool.
        tool_calls = [item for item in response.output if item.type == "function_call"]

        # No tool calls means the model is done and gave us a normal answer
        # `return` hands the answer back to main() and ends this function
        # (and therefore this while loop).
        if not tool_calls:
            return response.output_text

        # Otherwise, run each requested tool and add its result to the history.
        for tool_call in tool_calls:
            result = run_tool(tool_call)
            messages.append(
                {
                    "type": "function_call_output",
                    # Links this result to its request ("call_...", not the "fc_..." id).
                    "call_id": tool_call.call_id,
                    "output": result,
                }
            )
        # Back to the top of the loop: the model now sees the tool results
        # and decides what to do next (more tools, or a final answer).

# ---------------------------------------------------------------------------
# main(): the chat loop
# ---------------------------------------------------------------------------
def main():
    # Start the history with the system prompt. A "system" message sets the
    # model's instructions. It's sent with every request, because the whole
    # history is.
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Mini agent ready. Type 'exit' to quit.")
    while True:
        # "\n" is a newline, which adds a blank line before the prompt.
        user_input = input("\nYou: ")
        if user_input.strip().lower() in ("exit", "quit"):
            break
        messages.append({"role": "user", "content": user_input})
        # One user message can trigger many tool calls. run_agent() handles
        # all of them and returns only the final answer.
        reply = run_agent(messages)
        print(f"\nAgent: {reply}")


# __name__ is "__main__" only when this file is run directly
# (uv run python agent_2.py). If another file imports this one, __name__ is
# "agent_2" and main() does NOT run automatically. This is a standard Python
# pattern that lets the file be both a runnable script and an importable module.
if __name__ == "__main__":
    main()
