import os
from .generator import example_india_independence, save_timeline
from .rag import SimpleRAG
from .agent import SimpleAgent


def ensure_data_dir():
    os.makedirs("./data", exist_ok=True)


def run_example():
    ensure_data_dir()
    timeline = example_india_independence()
    save_timeline("./data/india_independence.json", timeline)
    print("Wrote example timeline to ./data/india_independence.json")

    # Build RAG index from descriptions
    docs = [f"{e['year']}: {e['title']} - {e['description']}" for e in timeline]
    rag = SimpleRAG()
    rag.index_documents(docs)
    print("Indexed example documents for retrieval.")

    # simple retrieval + agent answer
    q = "What major event happened in 1947?"
    results = rag.retrieve(q, top_k=2)
    retrieved_texts = []
    for idx, dist in results:
        # load docs file
        with open(f"{rag.index_path}/docs.txt", "r", encoding="utf-8") as f:
            lines = f.readlines()
        retrieved_texts.append(lines[idx].strip())
    agent = SimpleAgent()
    answer = agent.answer_with_rag(q, retrieved_texts)
    print("Question:", q)
    print("Answer:\n", answer)


if __name__ == "__main__":
    run_example()
