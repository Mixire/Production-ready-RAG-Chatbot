from typing import List
from langchain_huggingface import HuggingFaceEmbeddings
from ..config import settings

class EmbeddingModel:
    """
    Wrapper around HuggingFace sentence-transformers.
    Model: all-MiniLM-L6-v2
    """

    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.model_name,
            model_kwargs={'device': 'cpu'}, # Use CPU as per spec
            encode_kwargs={'normalize_embeddings': True}
        )

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embeds a list of document chunks."""
        return self.embeddings.embed_documents(texts)

    def embed_query(self, query: str) -> List[float]:
        """Embeds a single query string."""
        return self.embeddings.embed_query(query)
