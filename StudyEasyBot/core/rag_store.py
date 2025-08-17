
"""
core/rag_store.py
------------------
A minimal RAG memory that chunks text, embeds it, and enables similarity search.
"""

from typing import List, Dict, Tuple
import faiss
from .models import load_embedder

class RAGStore:
    def __init__(self):
        self.chunks: List[str] = []
        self.metas: List[Dict] = []
        self.index = None
        self.emb_dim = None
        self._embedder = load_embedder()

    @staticmethod
    def chunk_text(text: str, chunk_words: int = 400) -> List[str]:
        words = text.split()
        return [' '.join(words[i:i+chunk_words]) for i in range(0, len(words), chunk_words)]

    def add_text(self, text: str, source: str = "user") -> None:
        chunks = self.chunk_text(text)
        embs = self._embedder.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
        if self.index is None:
            self.emb_dim = embs.shape[1]
            self.index = faiss.IndexFlatIP(self.emb_dim)
        self.index.add(embs)

        start_id = len(self.chunks)
        self.chunks.extend(chunks)
        for i in range(len(chunks)):
            self.metas.append({"source": source, "chunk_id": start_id + i})

    def search(self, query: str, top_k: int = 4) -> List[Tuple[str, Dict, float]]:
        if not self.chunks:
            return []
        q_emb = self._embedder.encode([query], convert_to_numpy=True, normalize_embeddings=True)
        D, I = self.index.search(q_emb, min(top_k, len(self.chunks)))
        return [
            (self.chunks[idx], self.metas[idx], float(score))
            for score, idx in zip(D[0], I[0])
            if idx != -1
        ]
