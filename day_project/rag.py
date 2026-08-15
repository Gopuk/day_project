from typing import List, Tuple
import os
import numpy as np
from sentence_transformers import SentenceTransformer
import hnswlib


class SimpleRAG:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", index_path: str = "./data/vectors"):
        self.model = SentenceTransformer(model_name)
        self.index_path = index_path
        os.makedirs(self.index_path, exist_ok=True)
        self.dim = self.model.get_sentence_embedding_dimension()
        self.index = None

    def _init_index(self, max_elements: int = 10000):
        p = hnswlib.Index(space='cosine', dim=self.dim)
        p.init_index(max_elements=max_elements, ef_construction=200, M=16)
        self.index = p

    def index_documents(self, docs: List[str]):
        if self.index is None:
            self._init_index(max_elements=max(1000, len(docs)))
        embeddings = self.model.encode(docs, show_progress_bar=True)
        ids = np.arange(len(docs))
        self.index.add_items(embeddings, ids)
        # persist
        self.index.save_index(f"{self.index_path}/index.bin")
        # save docs
        with open(f"{self.index_path}/docs.txt", "w", encoding="utf-8") as f:
            for d in docs:
                f.write(d.replace('\n',' ')+"\n")

    def load_index(self):
        p = hnswlib.Index(space='cosine', dim=self.dim)
        p.load_index(f"{self.index_path}/index.bin")
        self.index = p

    def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[int, float]]:
        emb = self.model.encode([query])[0]
        labels, distances = self.index.knn_query(emb, k=top_k)
        # labels is shape (1, k)
        return list(zip(labels[0].tolist(), distances[0].tolist()))
