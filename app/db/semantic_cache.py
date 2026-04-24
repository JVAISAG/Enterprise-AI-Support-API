import numpy as np
from typing import Optional, Dict, Any

class SemanticCache:
    def __init__(self, threshold: float = 0.95):
        # In a production environment with high volume, this would be Redis with RediSearch
        # or a FAISS index. For a "simple" version, we use a list of entries.
        self.cache: list[Dict[str, Any]] = []
        self.threshold = threshold

    def _cosine_similarity(self, v1: list[float], v2: list[float]) -> float:
        a = np.array(v1)
        b = np.array(v2)
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot_product / (norm_a * norm_b)

    async def get(self, query_embedding: list[float]) -> Optional[Dict[str, Any]]:
        for entry in self.cache:
            similarity = self._cosine_similarity(query_embedding, entry["embedding"])
            if similarity >= self.threshold:
                return entry["response"]
        return None

    async def set(self, query_embedding: list[float], response: Dict[str, Any]):
        self.cache.append({
            "embedding": query_embedding,
            "response": response
        })

semantic_cache = SemanticCache()
