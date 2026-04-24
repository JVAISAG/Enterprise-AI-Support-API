import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
from app.services.embedding import embedding_service
from typing import List, Dict, Any

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH,
            settings=ChromaSettings(allow_reset=True)
        )
        # Use our local embedding service instead of Chroma's defaults
        self.collection = self.client.get_or_create_collection(
            name="support_policy",
            metadata={"hnsw:space": "cosine"}
        )

    async def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]] = None, ids: List[str] = None):
        embeddings = embedding_service.get_multiple_embeddings(texts)
        if ids is None:
            import uuid
            ids = [str(uuid.uuid4()) for _ in texts]
        
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

    async def query(self, query_text: str, n_results: int = 3) -> List[Dict[str, Any]]:
        query_embedding = embedding_service.get_embeddings(query_text)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results for easier consumption
        formatted_results = []
        if results["documents"]:
            for i in range(len(results["documents"][0])):
                formatted_results.append({
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0
                })
        return formatted_results

vector_store = VectorStore()
