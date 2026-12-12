"""Level 2: OpenAI Agents SDK. Your functions, their loop. Sessions give you memory for free."""

# A coding agent built with the OpenAI Agents SDK.
#
# In the plain-Python version we wrote the agent loop ourselves: send the
# conversation to the model, check whether it asked for a tool, run the tool,
# send the result back, and repeat until the model gives a final answer.
# The Agents SDK runs that loop for us. We only provide:
#   1. Tools   - Python functions the model is allowed to call.
#   2. Agent   - instructions (the system prompt), a model, and the tools.
#   3. Runner  - runs the agent on one message and returns the final answer.
# A Session stores the conversation, so the agent remembers earlier turns.

import os  # standard library: environment variables and directory listings
import subprocess  # standard library: runs shell commands from Python

# The SDK is installed as openai-agents but imported as `agents`.
# (A different, unrelated package on PyPI is called `agents`; don't install that one.)
from agents import Agent, Runner, SQLiteSession, function_tool
from dotenv import load_dotenv  # third-party: reads settings from a .env file

# -------- settings --------

# load_dotenv() looks for a file named .env, starting in this script's folder
# and moving up through parent folders until it finds one. Here it finds
# 2_openai/.env. Each NAME=value line in that file becomes an environment
# variable for this program, readable with os.getenv("NAME").
# A variable that is already set in your shell is NOT replaced: the shell's
# value wins. (load_dotenv(override=True) would let the .env file win.)
load_dotenv()

# uv add openai-agents python-dotenv
#
# os.getenv() returns the variable's value, or None if it isn't set.
# We never pass the key to the SDK ourselves: the SDK's OpenAI client reads
# OPENAI_API_KEY from the environment. We read it here only to check it exists.

# Fail early with a clear message instead of a confusing error later.
# `not OPENAI_API_KEY` is True for both None (missing) and "" (empty).
# raise RuntimeError(...) stops the program and prints the message.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Add it to the .env file beside agent.py."
    )

# The model name, for example "gpt-5-mini". Unlike CrewAI, the SDK does not
# look for this variable itself: we pass it to each Agent with model=... below.
# handoff_guardrail.py imports it from here too.
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME")
if not OPENAI_MODEL_NAME:
    raise RuntimeError(
        "OPENAI_MODEL_NAME is not set. Add it to the .env file beside agent.py."
    )


# -------- tools are plain Python functions, the SDK reads the docstrings --------
#
# @function_tool turns the function below it into a tool the model can call.
# The SDK builds what the model sees from the function itself:
#   - the function name (list_files) is the tool's name,
#   - the docstring is its description, which is how the model decides when
#     to use it, so write it for the model to read,
#   - the parameters and their type hints (path: str) become the JSON schema
#     of arguments the model must supply.
# In the plain-Python version we wrote that schema by hand.
#
# Whatever a tool returns is sent back to the model as the tool's result,
# so every tool returns a string.
#
# If a tool raises an error (a missing file, for example), the SDK catches it
# and tells the model only "An error occurred while running the tool.", not
# the actual error message.


@function_tool
def list_files(path: str = ".") -> str:
    """List the files in a directory. Folders end with /."""
    # os.scandir() yields one entry per file or folder in `path`.
    # "." means the current folder: the one you ran the script from.
    # The list comprehension adds "/" to folder names so the model can tell
    # files and folders apart.
    entries = [e.name + ("/" if e.is_dir() else "") for e in os.scandir(path)]
    # Join the sorted names with newlines. An empty folder gives "", which is
    # falsy, so `or` returns the placeholder text instead.
    return "\n".join(sorted(entries)) or "(empty directory)"


@function_tool
def read_file(path: str) -> str:
    """Read a text file and return its contents."""
    # `with` closes the file automatically when the block ends, even after an
    # error. "r" opens it for reading; encoding="utf-8" decodes the bytes as
    # UTF-8 text instead of Windows' default code page.
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@function_tool
def write_file(path: str, content: str) -> str:
    """Create or overwrite a text file with the given content."""
    # "w" creates the file, or empties it first if it already exists.
    # This tool does not ask before overwriting.
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    # Tell the model the write worked, so it can move on.
    return f"Saved {path} ({len(content)} characters)"


@function_tool
def run_command(command: str) -> str:
    """Run a shell command and return its output. The user approves it first."""
    # Ask the person at the keyboard before running anything the model wrote.
    # Anything other than "y" (after removing spaces and lowercasing) declines.
    answer = input(f"  Run '{command}'? [y/N] ")
    if answer.strip().lower() != "y":
        # Returning a message, rather than raising an error, lets the model
        # know it was refused so it can try something else.
        return "The user declined to run this command."
    # shell=True runs the command through the system shell (cmd.exe on
    # Windows), so the model can write it exactly as you would type it.
    # capture_output=True collects stdout and stderr instead of printing them.
    # text=True returns them as str rather than bytes.
    # timeout=120 stops waiting after 120 seconds.
    result = subprocess.run(
        command, shell=True, capture_output=True, text=True, timeout=120
    )
    # Combine normal output and error output so the model sees both.
    output = (result.stdout + result.stderr).strip()
    # Some commands print nothing; report the exit code instead (0 = success).
    return output or f"(no output, exit code {result.returncode})"


# -------- the agent: system prompt + tools, the SDK runs the loop --------
#
# name: shown in traces and used when other agents hand off to this one.
# instructions: the system prompt, sent to the model at the start of every run.
# model: which OpenAI model to call.
# tools: the only functions this agent is allowed to call.

agent = Agent(
    name="Mini coding agent",
    instructions=(
        "You are a coding agent running in the user's terminal. "
        "Use your tools to complete the user's task, then briefly summarize what you did. "
        "The working directory is the folder the user launched you from."
    ),
    model=OPENAI_MODEL_NAME,
    tools=[list_files, read_file, write_file, run_command],
)


def main():
    # A session stores the conversation history between turns, so you can say
    # "now add a test for it" and the agent knows what "it" is.
    # "mini-agent" is the session's ID. With no file path given, SQLiteSession
    # keeps the history in memory, so it is lost when the program exits.
    # SQLiteSession("mini-agent", "history.db") would save it to a file instead.
    session = SQLiteSession("mini-agent")
    print("Mini agent ready. Type 'exit' to quit.")

    # A simple chat loop: one user message per pass.
    while True:
        user_input = input("\nYou: ")
        if user_input.strip().lower() in ("exit", "quit"):
            break  # leave the while loop, which ends the program

        # run_sync() runs the whole agent loop for this one message and waits
        # until it finishes: call the model, run any tools it asks for, send
        # the results back, and repeat until the model answers without a tool.
        # It stops with a MaxTurnsExceeded error after 10 model calls
        # (change it with max_turns=...).
        # session=session loads earlier turns first and saves this one after.
        result = Runner.run_sync(agent, user_input, session=session)

        # final_output is the model's last answer, as text.
        print(f"\nAgent: {result.final_output}")


# This block runs only when the file is started directly
# (uv run python agent.py), not when handoff_guardrail.py imports it.
if __name__ == "__main__":
    main()
