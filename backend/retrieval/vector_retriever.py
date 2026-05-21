from typing import List
from ..vectorstore.store import VectorStore, RetrievedChunk
from ..config import settings

class VectorRetriever:
    """
    Stage 1: ChromaDB semantic search.
    """

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def retrieve(self, query: str, k: int = settings.VECTOR_SEARCH_TOP_K) -> List[RetrievedChunk]:
        """
        Returns top-k semantically similar chunks from vector store.
        """
        return self.vector_store.similarity_search(query, k=k)
