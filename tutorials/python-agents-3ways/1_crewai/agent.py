# A coding agent built with CrewAI.
#
# In the plain-Python version we wrote the agent loop ourselves: send the
# conversation to the model, check whether it asked for a tool, run the tool,
# send the result back, and repeat until the model gives a final answer.
# CrewAI runs that loop for us. We only describe three things:
#   1. Tools   - Python functions the model is allowed to call.
#   2. Agent   - who the model should act as, and which tools it may use.
#   3. Task    - what the agent should do this time.
# A Crew then puts agents and tasks together and runs them.

import os  # standard library: environment variables and directory listings
import subprocess  # standard library: runs shell commands from Python

from crewai import Agent, Crew, Task  # the three building blocks described above
from crewai.tools import tool  # decorator that turns a function into a CrewAI tool
from dotenv import load_dotenv  # third-party: reads settings from a .env file

# -------- settings --------

# load_dotenv() looks for a file named .env, starting in this script's folder
# and moving up through parent folders until it finds one. Here it finds
# 1_crewai/.env. Each NAME=value line in that file becomes an environment
# variable for this program, readable with os.getenv("NAME").
# A variable that is already set in your shell is NOT replaced: the shell's
# value wins. (load_dotenv(override=True) would let the .env file win.)
load_dotenv()

# os.getenv() returns the variable's value, or None if it isn't set.
# We never pass the key to CrewAI ourselves: CrewAI reads OPENAI_API_KEY from
# the environment when it calls OpenAI. We read it here only to check it exists.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Fail early with a clear message instead of a confusing error later.
# `not OPENAI_API_KEY` is True for both None (missing) and "" (empty).
# raise RuntimeError(...) stops the program and prints the message.
if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Add it to the .env file beside agent.py."
    )

# The model name, for example "gpt-5-mini". The Agent below has no llm=
# argument, so CrewAI picks the model from the environment, checking MODEL,
# then MODEL_NAME, then OPENAI_MODEL_NAME. If none were set, it would quietly
# use its own default model, which is why we check that this one is set.
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME")
if not OPENAI_MODEL_NAME:
    raise RuntimeError(
        "OPENAI_MODEL_NAME is not set. Add it to the .env file beside agent.py."
    )

# -------- the same 4 tools as always, now wearing CrewAI decorators --------
#
# @tool("Name") wraps the function below it in a CrewAI Tool object.
# CrewAI builds what the model sees from the function itself:
#   - the name in quotes is the tool's name,
#   - the docstring (the """...""" line) is its description, which is how the
#     model decides when to use it, so write it for the model to read,
#   - the parameters and their type hints (path: str) become the arguments
#     the model must supply.
# In the plain-Python version we wrote that JSON schema by hand.
#
# Whatever a tool returns is sent back to the model as the tool's result,
# so every tool returns a string.
#
# Note: CrewAI caches tool results by default. If the model calls the same
# tool with exactly the same arguments twice, the second call may return the
# first result without running the function again.


@tool("List files")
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


@tool("Read file")
def read_file(path: str) -> str:
    """Read a text file and return its contents."""
    # `with` closes the file automatically when the block ends, even after an
    # error. "r" opens it for reading; encoding="utf-8" decodes the bytes as
    # UTF-8 text instead of Windows' default code page.
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@tool("Write file")
def write_file(path: str, content: str) -> str:
    """Create or overwrite a text file with the given content."""
    # "w" creates the file, or empties it first if it already exists.
    # This tool does not ask before overwriting.
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    # Tell the model the write worked, so it can move on.
    return f"Saved {path} ({len(content)} characters)"


@tool("Run command")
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


# -------- the agent: no loop, no schemas, just a description --------
#
# role, goal and backstory are plain text. CrewAI puts them into the prompt it
# sends to the model, so they shape how the agent behaves.
# tools lists the only functions this agent is allowed to call.
# verbose=True prints each step (the model's reasoning, tool calls and tool
# results) to the terminal so you can watch the agent work.
# There is no llm= argument: the model comes from OPENAI_MODEL_NAME (see above).

coder = Agent(
    role="Coding Assistant",
    goal="Complete the user's task using your tools, then summarize what you did.",
    backstory="A careful developer working inside the user's project folder.",
    tools=[list_files, read_file, write_file, run_command],
    verbose=True,
)


def main():
    # Ask what the agent should do, for example "Create hello.py and run it".
    request = input("What should the agent do? ")

    # A Task is one piece of work given to one agent.
    # description: what to do (here, exactly what you typed).
    # expected_output: what the finished answer should look like. CrewAI adds
    # it to the prompt so the agent knows when it is done.
    task = Task(
        description=request,
        expected_output="A short summary of what was done.",
        agent=coder,
    )

    # A Crew runs its tasks in order (the default "sequential" process), each
    # with its assigned agent. Here there is one agent and one task.
    crew = Crew(agents=[coder], tasks=[task])

    # kickoff() starts the run and blocks until it finishes. Behind the scenes
    # CrewAI runs the agent loop: call the model, run any tools it asks for,
    # send the results back, and repeat until the model gives its final answer.
    result = crew.kickoff()

    # result is a CrewOutput object; printing it shows the final answer text.
    print(f"\n{result}")


# This block runs only when the file is started directly
# (uv run python agent.py), not when another file imports it.
if __name__ == "__main__":
    main()
