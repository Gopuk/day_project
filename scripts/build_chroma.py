"""Build a Chroma vectorstore from sample timeline data.

Usage:
  python scripts/build_chroma.py

Requires `OPENAI_API_KEY` in environment for OpenAI embeddings.
"""
import os
import json
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma


DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "india_independence_sample.json")
PERSIST_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "chroma")


def load_texts():
    if not os.path.exists(DATA_PATH):
        print("Sample data not found at", DATA_PATH)
        return []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        arr = json.load(f)
    texts = [f"{e['year']}: {e['title']} - {e['description']}" for e in arr]
    return texts


def build():
    texts = load_texts()
    if not texts:
        print("No texts to index")
        return
    embeddings = OpenAIEmbeddings()
    os.makedirs(PERSIST_DIR, exist_ok=True)
    db = Chroma.from_texts(texts, embeddings, persist_directory=PERSIST_DIR)
    db.persist()
    print(f"Chroma vectorstore built at {PERSIST_DIR}")


if __name__ == "__main__":
    build()
