from dataclasses import dataclass
from typing import List
from .vector_retriever import VectorRetriever
from .reranker import CrossEncoderReranker, RankedChunk

@dataclass
class RetrievalResult:
    chunks: List[RankedChunk]
    formatted_context: str
    vector_candidates_count: int
    reranked_count: int

class TwoStageRetriever:
    """
    Orchestrates vector search (Stage 1) + reranking (Stage 2).
    """

    def __init__(self, vector_retriever: VectorRetriever, reranker: CrossEncoderReranker):
        self.vector_retriever = vector_retriever
        self.reranker = reranker

    def retrieve(self, query: str) -> RetrievalResult:
        """
        Full two-stage retrieval for a query.
        """
        # Stage 1: Vector Search
        candidates = self.vector_retriever.retrieve(query)
        
        # Stage 2: Reranking
        ranked_chunks = self.reranker.rerank(query, candidates)
        
        # Format context
        formatted_context = self.format_context(ranked_chunks)
        
        return RetrievalResult(
            chunks=ranked_chunks,
            formatted_context=formatted_context,
            vector_candidates_count=len(candidates),
            reranked_count=len(ranked_chunks)
        )

    def format_context(self, chunks: List[RankedChunk]) -> str:
        """
        Formats ranked chunks into LLM prompt context string.
        """
        context_parts = []
        for chunk in chunks:
            context_parts.append(
                f"[Source: {chunk.source_filename}, Page: {chunk.page_number}]\n"
                f"{chunk.text}\n"
                f"---"
            )
        return "\n".join(context_parts)
