# v0 - a plain chat call. No tools, no loop, no memory.
# The model can only answer from what it already knows: it cannot see your
# files or the current time. Every later step builds on this one.

import sys
from pathlib import Path

from dotenv import dotenv_values
from openai import OpenAI

sys.stdout.reconfigure(encoding="utf-8")  # so emoji don't crash the Windows console

# Settings come from the .env file next to this script, not from environment
# variables. dotenv_values returns a dict and does not change os.environ;
# interpolate=False keeps values exactly as written (no ${VAR} expansion).
# Stop early with a clear message if either setting is missing.
config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("OPENAI_API_KEY")
MODEL = config.get("OPENAI_MODEL")
if not api_key or not MODEL:
    sys.exit("Set OPENAI_API_KEY and OPENAI_MODEL in the .env beside this script.")

# One client for the whole session. It holds the key and base URL; each call
# below is a separate, stateless HTTPS request.
client = OpenAI(api_key=api_key, base_url="https://api.openai.com/v1")

# chat() sends one request to the Chat Completions API. The messages list is
# the model's entire context: a system message (who the assistant is) and the
# user's question. Nothing carries over between calls - the list is rebuilt
# for every question, so the model has no memory of earlier ones.
def chat(user_message: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful personal assistant."},
            {"role": "user", "content": user_message},
        ],
    )
    # The reply comes back as a list of choices (normally one). content can be
    # None, so fall back to an empty string.
    return response.choices[0].message.content or ""

# A simple read-eval-print loop: read a question, call the model, print the
# answer. Ctrl+C, or end of input (Ctrl+Z then Enter on Windows), exits.
if __name__ == "__main__":
    print(f"v0 assistant ({MODEL}) - ctrl+c to quit")
    try:
        while True:
            question = input("\nyou: ")
            print("\nassistant:", chat(question))
    except (EOFError, KeyboardInterrupt):
        print("\nbye!")
