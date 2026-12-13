"""A tiny RAG (Retrieval-Augmented Generation) bot in plain Python.

RAG answers questions from your own documents in two stages:

1. Indexing (once, at startup):
   split every Markdown file in docs/ into paragraphs ("chunks"), then turn
   each chunk into an embedding: a list of numbers that captures its meaning.
2. Answering (for every question):
   embed the question the same way, find the chunks whose embeddings are
   closest to it, and give only those chunks to the LLM along with the question.

The LLM never sees the whole document set, only the few paragraphs that look
most relevant. That keeps prompts small and lets the model answer from facts
it was never trained on.
"""

# Standard library
import os  # read environment variables
from pathlib import Path  # find the docs/ folder next to this file

# Third-party packages, installed with `uv add`
import numpy as np  # fast maths on arrays of numbers (the embeddings)
import openai  # the package itself, used here only for its error classes
from dotenv import load_dotenv  # reads settings from a .env file
from openai import OpenAI  # the client that talks to the OpenAI API

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# load_dotenv() copies KEY=value lines from a .env file into the environment.
# It looks for .env in this script's folder first, then in each parent folder,
# and uses the first one it finds. Values already set in the environment win.
load_dotenv()

# os.getenv() returns None if a variable is missing, so check before going on.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # your secret key: never commit it
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME")  # the chat model that writes answers
if not OPENAI_API_KEY or not OPENAI_MODEL_NAME:
    raise RuntimeError(
        "Set OPENAI_API_KEY and OPENAI_MODEL_NAME in the .env beside this script."
    )

# The embedding model turns text into vectors. It is a different, much cheaper
# model than the chat model. The same model must embed both the documents and
# the questions, or their vectors cannot be compared.
EMBED_MODEL = os.getenv("EMBED_MODEL")
if not EMBED_MODEL:
    raise RuntimeError(
        "Set EMBED_MODEL in the .env beside this script."
    )

# One client is reused for every API call in this script.
client = OpenAI(api_key=OPENAI_API_KEY)


# ---------------------------------------------------------------------------
# Helpers that call OpenAI
# ---------------------------------------------------------------------------


def embed(texts):
    """Turn a list of strings into a 2-D numpy array, one row per string.

    The API accepts many strings in one request, so all the document chunks
    are embedded in a single call at startup. Each row is one vector
    (1,536 numbers for text-embedding-3-small).
    """
    response = client.embeddings.create(model=EMBED_MODEL, input=texts)
    # response.data holds one result per input, in the same order as `texts`.
    return np.array([d.embedding for d in response.data])


def ask_llm(prompt):
    """Send a prompt to the chat model and return its reply as plain text.

    This uses the Responses API: `input` can be a plain string, and
    `output_text` joins all the text the model produced into one string.
    """
    response = client.responses.create(model=OPENAI_MODEL_NAME, input=prompt)
    return response.output_text


# ---------------------------------------------------------------------------
# Indexing: load the documents and embed them (runs once at startup)
# ---------------------------------------------------------------------------

chunks = []  # the text of every paragraph, from every file
# Path(__file__).with_name("docs") is the docs/ folder beside rag.py, so the
# script works no matter which folder you run it from.
for file in Path(__file__).with_name("docs").glob("*.md"):
    # A blank line ("\n\n") separates paragraphs in Markdown, so each
    # paragraph becomes one chunk. Real systems often split by length instead,
    # but paragraphs keep each chunk about a single idea.
    paragraphs = file.read_text(encoding="utf-8").split("\n\n")
    # Keep non-empty paragraphs; skip "# Title" lines, which say little on their own.
    chunks += [p.strip() for p in paragraphs if p.strip() and not p.startswith("#")]

# Stop early with a clear message rather than sending an empty list to the API.
if not chunks:
    raise RuntimeError("No .md files with text found in the docs folder beside rag.py.")


# chunk_vectors[i] is the embedding of chunks[i]. This is the whole "vector
# database": a numpy array kept in memory and rebuilt each time the script
# starts. Fine for a few dozen paragraphs; large sets use a real vector store.
chunk_vectors = embed(chunks)
print(f"Indexed {len(chunks)} chunks\n")


# ---------------------------------------------------------------------------
# Retrieval: find the chunks most similar to a question
# ---------------------------------------------------------------------------


def retrieve(question, k=3):
    """Return the k chunks whose meaning is closest to the question."""
    # embed() takes a list and returns one row per item; [0] takes the only row.
    q = embed([question])[0]
    # Cosine similarity: the dot product of two vectors divided by the product
    # of their lengths. It scores from -1 to 1, and higher means more similar.
    #   chunk_vectors @ q                       -> one dot product per chunk
    #   np.linalg.norm(chunk_vectors, axis=1)   -> the length of each chunk vector
    #   np.linalg.norm(q)                       -> the length of the question vector
    # The result `scores` has one number per chunk.
    scores = (
        chunk_vectors @ q / (np.linalg.norm(chunk_vectors, axis=1) * np.linalg.norm(q))
    )
    # np.argsort sorts from lowest to highest and returns positions, not scores.
    # [::-1] reverses that to highest first, and [:k] keeps the top k.
    return [chunks[i] for i in np.argsort(scores)[::-1][:k]]


# ---------------------------------------------------------------------------
# Answering: the question loop
# ---------------------------------------------------------------------------

while True:
    question = input("Ask: ").strip()
    if question.lower() in ("exit", "quit"):
        break
    if not question:  # ignore an empty Enter
        continue
    # Both steps call OpenAI. If one fails (network, rate limit, bad model name),
    # report it and ask for the next question instead of ending the program.
    try:
        # Join the top chunks into one block of text, separated by blank lines.
        context = "\n\n".join(retrieve(question))
        # This prompt is the "augmented" part of RAG: the retrieved context is
        # pasted in, and the model is told to use only that. The "I don't know"
        # instruction stops it from guessing when retrieval found nothing useful.
        prompt = f"""Answer the question using ONLY the context below.
                    If the answer isn't in the context, say "I don't know".

Context:
{context}

Question: {question}"""
        print("\n" + ask_llm(prompt) + "\n")
    # openai.APIError covers every error the API can raise: connection
    # problems, timeouts, bad requests and authentication failures.
    except openai.APIError as e:
        print(f"\nOpenAI error: {e}\n")
