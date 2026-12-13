import os
from pathlib import Path

import numpy as np
import openai
from dotenv import load_dotenv  # third-party: reads settings from a .env file
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME")
if not OPENAI_API_KEY or not OPENAI_MODEL_NAME:
    raise RuntimeError(
        "Set OPENAI_API_KEY and OPENAI_MODEL_NAME in the .env beside this script."
    )

EMBED_MODEL = os.getenv("EMBED_MODEL")
if not EMBED_MODEL:
    raise RuntimeError(
        "Set EMBED_MODEL in the .env beside this script."
    )

client = OpenAI(api_key=OPENAI_API_KEY)


def embed(texts):
    response = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return np.array([d.embedding for d in response.data])


def ask_llm(prompt):
    response = client.responses.create(model=OPENAI_MODEL_NAME, input=prompt)
    return response.output_text


chunks = []
for file in Path(__file__).with_name("docs").glob("*.md"):
    paragraphs = file.read_text(encoding="utf-8").split("\n\n")
    # Keep non-empty paragraphs; skip "# Title" lines, which say little on their own.
    chunks += [p.strip() for p in paragraphs if p.strip() and not p.startswith("#")]

if not chunks:
    raise RuntimeError("No .md files with text found in the docs folder beside rag.py.")


chunk_vectors = embed(chunks)
print(f"Indexed {len(chunks)} chunks\n")


def retrieve(question, k=3):
    q = embed([question])[0]
    scores = (
        chunk_vectors @ q / (np.linalg.norm(chunk_vectors, axis=1) * np.linalg.norm(q))
    )
    return [chunks[i] for i in np.argsort(scores)[::-1][:k]]


while True:
    question = input("Ask: ").strip()
    if question.lower() in ("exit", "quit"):
        break
    if not question:
        continue
    # Both steps call OpenAI. If one fails (network, rate limit, bad model name),
    # report it and ask for the next question instead of ending the program.
    try:
        context = "\n\n".join(retrieve(question))
        prompt = f"""Answer the question using ONLY the context below.
                    If the answer isn't in the context, say "I don't know".

Context:
{context}

Question: {question}"""
        print("\n" + ask_llm(prompt) + "\n")
    except openai.APIError as e:
        print(f"\nOpenAI error: {e}\n")
