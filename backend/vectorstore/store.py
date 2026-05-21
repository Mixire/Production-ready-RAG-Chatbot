import chromadb
from chromadb.config import Settings
import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional
from .embeddings import EmbeddingModel
from ..ingestion.chunker import DocumentChunk
from ..config import settings

@dataclass
class RetrievedChunk:
    chunk_id: str
    text: str
    source_filename: str
    page_number: int
    element_type: str
    similarity_score: float

class VectorStore:
    """
    ChromaDB persistent vector store wrapper.
    """

    def __init__(self, persist_directory: str, embedding_model: EmbeddingModel):
        self.persist_directory = persist_directory
        self.embedding_model = embedding_model
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks: List[DocumentChunk]) -> None:
        """Batch-adds chunks. Embeddings computed internally."""
        ids = [c.chunk_id for c in chunks]
        texts = [c.text for c in chunks]
        metadatas = []
        for c in chunks:
            meta = {
                "source_filename": c.source_filename,
                "page_number": c.page_number,
                "element_type": c.element_type,
                "chunk_id": c.chunk_id,
                "ingested_at": datetime.datetime.now().isoformat()
            }
            metadatas.append(meta)
        
        # We can pass embeddings or let chroma use its own, but spec says use our EmbeddingModel
        embeddings = self.embedding_model.embed_documents(texts)
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )

    def similarity_search(self, query: str, k: int = 20) -> List[RetrievedChunk]:
        """
        Returns top-k semantically similar chunks.
        """
        query_embedding = self.embedding_model.embed_query(query)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=["documents", "metadatas", "distances"]
        )
        
        retrieved_chunks = []
        if not results["ids"]:
            return []
            
        for i in range(len(results["ids"][0])):
            retrieved_chunks.append(RetrievedChunk(
                chunk_id=results["ids"][0][i],
                text=results["documents"][0][i],
                source_filename=results["metadatas"][0][i]["source_filename"],
                page_number=results["metadatas"][0][i]["page_number"],
                element_type=results["metadatas"][0][i]["element_type"],
                # Chroma distances for cosine are 1 - similarity, so similarity = 1 - distance
                similarity_score=1.0 - results["distances"][0][i]
            ))
        return retrieved_chunks

    def delete_by_source(self, source_filename: str) -> int:
        """Deletes all chunks for document. Returns count deleted."""
        # Get count before deletion
        results = self.collection.get(where={"source_filename": source_filename})
        count = len(results["ids"])
        if count > 0:
            self.collection.delete(where={"source_filename": source_filename})
        return count

    def list_documents(self) -> List[Dict]:
        """Returns list of {filename, chunk_count, ingested_at} per document."""
        metadatas = self.collection.get(include=["metadatas"])["metadatas"]
        if not metadatas:
            return []
            
        docs = {}
        for meta in metadatas:
            filename = meta["source_filename"]
            if filename not in docs:
                docs[filename] = {
                    "filename": filename,
                    "chunk_count": 0,
                    "ingested_at": meta["ingested_at"]
                }
            docs[filename]["chunk_count"] += 1
            
        return list(docs.values())

    def count(self) -> int:
        """Returns total number of chunks stored."""
        return self.collection.count()
