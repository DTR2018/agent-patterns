"""
agent_0.py - A simple chatbot (not an agent yet).

This script lets you have a back-and-forth conversation with an OpenAI model
in your terminal. It has no tools, so the model can only answer from what it
already knows. Later steps (agent_1.py, agent_2.py) add tools, which is what
turns a chatbot into an agent.

Run it with:  uv run python agent_0.py
Type "exit" or "quit" to stop.
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
# Imports are grouped: Python's standard library first, then third-party
# packages (installed with uv, listed in pyproject.toml), separated by a blank
# line. Ruff's import-sorting rule (I001) checks this layout.

import sys  # standard library: used here for sys.exit() to stop the program
from pathlib import Path  # standard library: works with file paths across OSes

from dotenv import dotenv_values  # third-party: reads settings from a .env file
from openai import OpenAI  # third-party: the official OpenAI Python SDK

# ---------------------------------------------------------------------------
# Configuration: load the API key and model name from .env
# ---------------------------------------------------------------------------
# Path(__file__) is the path of this script. .with_name(".env") swaps the
# file name for ".env", giving "the .env file in the same folder as this
# script". That means it is found no matter which folder you run from.
#
# dotenv_values() reads the file and returns a dictionary such as
# {"OPENAI_API_KEY": "sk-...", "OPENAI_MODEL": "gpt-5-mini"}.
# It does NOT change your shell's environment variables; it only returns a dict.
# interpolate=False stops it from expanding "${...}" inside values, so a key
# that happens to contain "$" is read exactly as written.
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)

# dict.get() returns the value for a key, or None if the key is missing.
# (config["OPENAI_API_KEY"] would raise a KeyError instead.)
api_key = config.get("OPENAI_API_KEY")

# Written in CAPITALS by convention: a "constant" that never changes while
# the program runs.
MODEL = config.get("OPENAI_MODEL")

# Fail early with a clear message if either setting is missing or empty.
# `not api_key` is True for both None and "" (an empty string).
# sys.exit("message") prints the message and ends the program with an error code.
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

# ---------------------------------------------------------------------------
# Create the API client
# ---------------------------------------------------------------------------
# The client object is what sends requests to OpenAI. The SDK only accepts
# keyword arguments here (api_key=...), not positional ones - OpenAI(api_key)
# raises a TypeError.
# base_url is not passed, so it uses the OPENAI_BASE_URL environment variable
# if set, otherwise the default https://api.openai.com/v1.
client = OpenAI(api_key=api_key)

# ---------------------------------------------------------------------------
# Conversation history
# ---------------------------------------------------------------------------
# The model has no memory between API calls. Every request must include the
# whole conversation so far, so we keep it in this list and resend it each turn.
# Each entry is a dictionary with a "role" (who said it) and "content" (what
# they said), e.g. {"role": "user", "content": "Hello"}.
messages = []

# ---------------------------------------------------------------------------
# The chat loop
# ---------------------------------------------------------------------------
# `while True` loops forever; the `break` below is the only way out.
while True:
    # input() shows the prompt, waits for you to type a line and press Enter,
    # and returns what you typed as a string.
    user_input = input("You: ")

    # .strip() removes spaces/newlines from both ends and .lower() makes it
    # lowercase, so "  EXIT " still counts. `in (...)` checks against both words.
    if user_input.strip().lower() in ("exit", "quit"):
        break  # leave the while loop, which ends the program

    # Add what you typed to the history.
    messages.append({"role": "user", "content": user_input})

    # Chat Completions API (replaced by the Responses API below)
    # response = client.chat.completions.create(
    #     model="gpt-5-mini",
    #     messages=messages,
    # )
    #
    # reply = response.choices[0].message.content

    # Responses API: the conversation goes in `input` (it accepts the same
    # role/content dicts), and `output_text` collects the reply text.
    #
    # This line sends an HTTP request to OpenAI and waits for the answer.
    # `response` is a Python object holding everything the API sent back.
    response = client.responses.create(
        model=MODEL,
        input=messages,
    )

    # output_text is a convenience property: it pulls the text out of the
    # response and joins it into one plain string.
    reply = response.output_text

    # Save the model's reply in the history too, so on the next turn the
    # model can "see" what it said before. role "assistant" means the model.
    messages.append({"role": "assistant", "content": reply})

    # print() with two arguments puts a space between them: "Bot: <reply>".
    print("Bot:", reply)
