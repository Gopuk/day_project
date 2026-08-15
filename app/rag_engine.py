from dotenv import load_dotenv
import os

load_dotenv()

PERSIST_DIR = os.getenv("VECTOR_STORE_PATH", "./data/chroma")


def build_rag_pipeline():
    """Builds a simple RAG pipeline using Chroma and OpenAI embeddings/LLM.

    Imports LangChain components lazily so the application can start even when
    heavy optional dependencies are not installed. The actual imports happen
    at runtime when the pipeline is required.
    """
    # lazy imports to avoid import-time failures
    from langchain.vectorstores import Chroma
    from langchain.embeddings import OpenAIEmbeddings
    from langchain.chains import RetrievalQA
    from langchain.llms import OpenAI

    embeddings = OpenAIEmbeddings()
    db = Chroma(persist_directory=PERSIST_DIR, embedding_function=embeddings)
    retriever = db.as_retriever(search_kwargs={"k": 5})
    llm = OpenAI(temperature=0.2)
    qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)
    return qa_chain


def retrieve_facts(topic: str) -> str:
    """Return retrieved facts as a plain text blob for a topic."""
    try:
        qa = build_rag_pipeline()
        resp = qa.run(f"verified facts about {topic}")
        return resp
    except Exception:
        # graceful fallback
        return f"No retrieved facts available for {topic}."
