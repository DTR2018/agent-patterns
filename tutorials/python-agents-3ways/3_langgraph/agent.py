"""Level 3: LangGraph. The agent is a graph you draw yourself: nodes, edges, and state."""

# A coding agent built with LangGraph.
#
# CrewAI and the OpenAI Agents SDK hide the agent loop. LangGraph makes you
# draw it, as a graph:
#   - State: the data passed around. Here it is just the list of messages.
#   - Nodes: Python functions. Each one reads the state and returns an update.
#       "agent" calls the model; "tools" runs the tools the model asked for.
#   - Edges: which node runs next. After "agent", go to "tools" if the model
#       asked for a tool, otherwise stop. After "tools", always go back to
#       "agent" so the model can see the results.
#
#   START -> agent --(tool calls?)--> tools
#              ^  \                     |
#              |   `--(no)--> END       |
#              `------------------------'
#
# That loop is the same one we wrote by hand in the plain-Python version.

# Standard library: environment variables, directory listings, shell commands.
import os
import subprocess

# Third-party:
#   load_dotenv      reads settings from a .env file
#   init_chat_model  creates a chat model from its name
#   SystemMessage, ToolMessage
#                    message types in the conversation history
#   tool             decorator that turns a function into a tool
#   InMemorySaver    keeps the graph's state between turns (memory)
#   StateGraph, MessagesState, START, END
#                    the graph, its state type, and its start and end markers
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, ToolMessage
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

# -------- settings --------

# load_dotenv() looks for a file named .env, starting in this script's folder
# and moving up through parent folders until it finds one. Here it finds
# 3_langgraph/.env. Each NAME=value line becomes an environment variable,
# readable with os.getenv("NAME"). A variable already set in your shell is
# NOT replaced (load_dotenv(override=True) would let the .env file win).
load_dotenv()

# We never pass the key to LangChain ourselves: the OpenAI client it creates
# reads OPENAI_API_KEY from the environment. We read it here only to check it
# exists, and fail early with a clear message if it doesn't.
# `not OPENAI_API_KEY` is True for both None (missing) and "" (empty).
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY is not set. Add it to the .env file in the project root."
    )

# The model name, for example "gpt-5-mini". It is passed to init_chat_model()
# below, which works out the provider from the name: names starting with
# "gpt-", "o1" or "o3" go to OpenAI. "openai:gpt-5-mini" names the provider
# explicitly, which is safer for model names it doesn't recognize.
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME")
if not OPENAI_MODEL_NAME:
    raise RuntimeError(
        "OPENAI_MODEL_NAME is not set. Add it to the .env file beside agent.py."
    )

# The system prompt. LangGraph doesn't store it for us: agent_node() below
# puts it in front of the conversation on every model call.
SYSTEM_PROMPT = (
    "You are a coding agent running in the user's terminal. "
    "Use your tools to complete the user's task, then briefly summarize what you did. "
    "The working directory is the folder the user launched you from."
)


# -------- the same 4 tools --------
#
# @tool turns the function below it into a LangChain tool. LangChain builds
# what the model sees from the function itself:
#   - the function name (list_files) is the tool's name,
#   - the docstring is its description, which is how the model decides when
#     to use it, so write it for the model to read,
#   - the parameters and their type hints (path: str) become the JSON schema
#     of arguments the model must supply.
# Whatever a tool returns becomes the tool result the model reads next.


@tool
def list_files(path: str = ".") -> str:
    """List the files in a directory. Folders end with /."""
    # os.scandir() yields one entry per file or folder in `path`.
    # `path or "."` also handles the model sending an empty string.
    # "." means the current folder: the one you ran the script from.
    # Folder names get a trailing "/" so the model can tell them from files.
    entries = [e.name + ("/" if e.is_dir() else "") for e in os.scandir(path or ".")]
    # An empty folder gives "", which is falsy, so `or` returns the placeholder.
    return "\n".join(sorted(entries)) or "(empty directory)"


@tool
def read_file(path: str) -> str:
    """Read a text file and return its contents."""
    # `with` closes the file automatically, even after an error.
    # encoding="utf-8" decodes the bytes as UTF-8 instead of Windows' default.
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@tool
def write_file(path: str, content: str) -> str:
    """Create or overwrite a text file with the given content."""
    # "w" creates the file, or empties it first if it already exists.
    # This tool does not ask before overwriting.
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    # Tell the model the write worked, so it can move on.
    return f"Saved {path} ({len(content)} characters)"


@tool
def run_command(command: str) -> str:
    """Run a shell command and return its output. The user approves it first."""
    # Ask the person at the keyboard before running anything the model wrote.
    # Anything other than "y" (after trimming spaces and lowercasing) declines.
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
    # A failing command does not raise an error here (no check=True): the
    # model gets its output and exit code and can decide what to do.
    result = subprocess.run(
        command, shell=True, capture_output=True, text=True, timeout=120
    )
    # Combine normal output and error output so the model sees both.
    output = (result.stdout + result.stderr).strip()
    # Some commands print nothing; report the exit code instead (0 = success).
    return output or f"(no output, exit code {result.returncode})"


# A dictionary from tool name to tool, e.g. {"list_files": list_files, ...},
# so tool_node() can look up the tool the model asked for by its name.
TOOLS = {t.name: t for t in [list_files, read_file, write_file, run_command]}

# init_chat_model() creates the chat model (a ChatOpenAI object here).
# bind_tools() attaches the tool schemas, so every call to `model` tells the
# model which tools exist. It doesn't run tools: tool_node() does that.
model = init_chat_model(OPENAI_MODEL_NAME).bind_tools(list(TOOLS.values()))


# -------- the nodes: each one is a function that updates the state --------
#
# MessagesState is a ready-made state with one key, "messages": the
# conversation so far. A node returns {"messages": [new messages]}, and
# LangGraph APPENDS them to the list rather than replacing it.


def agent_node(state: MessagesState):
    # Send the system prompt plus the whole conversation to the model.
    # The reply is an AIMessage. If the model wants tools, the reply's
    # .tool_calls lists them (name, arguments and an id for each call);
    # otherwise .tool_calls is empty and .content holds the answer.
    reply = model.invoke([SystemMessage(SYSTEM_PROMPT)] + state["messages"])
    return {"messages": [reply]}


def tool_node(state: MessagesState):
    results = []
    # The last message is the model's reply, which asked for one or more tools.
    for call in state["messages"][-1].tool_calls:
        try:
            # Look up the tool by name and run it with the model's arguments.
            output = TOOLS[call["name"]].invoke(call["args"])
        except Exception as e:
            # Hand the error back to the model so it can recover instead of crashing the graph.
            # Unlike the OpenAI Agents SDK, the model sees the real error, for
            # example "Error: FileNotFoundError: ...". An unknown tool name
            # (a KeyError from TOOLS[...]) is reported the same way.
            output = f"Error: {type(e).__name__}: {e}"
        # Every tool call needs a matching ToolMessage. tool_call_id links the
        # result to the request, so the model knows which result is which.
        results.append(ToolMessage(content=str(output), tool_call_id=call["id"]))
    return {"messages": results}


def should_continue(state: MessagesState):
    # Tool calls pending? Go run them. Otherwise the agent is done.
    # The value returned is the name of the next node, or END to stop.
    return "tools" if state["messages"][-1].tool_calls else END


# -------- the graph: you draw the agent loop as edges --------


def build_graph(checkpointer=None):
    # A StateGraph is a blueprint: nodes and edges over a state type.
    builder = StateGraph(MessagesState)

    # Register the nodes under names that the edges refer to.
    builder.add_node("agent", agent_node)
    builder.add_node("tools", tool_node)

    # START is a built-in marker for where every run begins.
    builder.add_edge(START, "agent")

    # A conditional edge: after "agent", call should_continue() to choose the
    # next step. The list names every place it may go, so LangGraph can check
    # the graph and draw it.
    builder.add_conditional_edges("agent", should_continue, ["tools", END])

    # A normal edge: after "tools", always go back to "agent". This edge is
    # what makes it a loop.
    builder.add_edge("tools", "agent")

    # compile() checks the graph and turns the blueprint into something you
    # can run with .invoke(). The checkpointer (if any) is attached here.
    return builder.compile(checkpointer=checkpointer)


def main():
    # The checkpointer saves the state after every node. Memory is free.
    # InMemorySaver keeps it in memory, so it is lost when the program exits.
    graph = build_graph(checkpointer=InMemorySaver())

    # The thread_id names a conversation. Every invoke() with the same
    # thread_id continues it: LangGraph loads the saved messages first.
    # A different thread_id would start a fresh conversation.
    config = {"configurable": {"thread_id": "chat"}}

    print("Mini agent ready. Type 'exit' to quit.")
    # A simple chat loop: one user message per pass.
    while True:
        user_input = input("\nYou: ")
        if user_input.strip().lower() in ("exit", "quit"):
            break  # leave the while loop, which ends the program

        # Run the graph on the new message. Only the new message is passed in:
        # the earlier ones come from the checkpointer. LangChain turns the
        # {"role": "user", ...} dict into a HumanMessage.
        # invoke() runs agent -> tools -> agent ... until should_continue()
        # returns END, then returns the final state.
        # There is no practical step limit by default (LangGraph allows about
        # 10,000 steps), so a model that keeps calling tools keeps running.
        # Pass {"recursion_limit": 25, ...} in config to cap it.
        state = graph.invoke(
            {"messages": [{"role": "user", "content": user_input}]}, config
        )

        # The last message in the state is the model's final answer.
        print(f"\nAgent: {state['messages'][-1].content}")


# This block runs only when the file is started directly
# (uv run python agent.py), not when another file imports it.
if __name__ == "__main__":
    main()
