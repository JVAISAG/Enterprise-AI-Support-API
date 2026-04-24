from sentence_transformers import SentenceTransformer
from app.core.config import settings
import torch

class EmbeddingService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            # Use CPU by default for stability in small containers, or CUDA if available
            device = "cuda" if torch.cuda.is_available() else "cpu"
            cls._instance.model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME, device=device)
        return cls._instance

    def get_embeddings(self, text: str) -> list[float]:
        return self.model.encode(text).tolist()

    def get_multiple_embeddings(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts).tolist()

embedding_service = EmbeddingService()
