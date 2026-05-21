from dataclasses import dataclass
from typing import List
from sentence_transformers import CrossEncoder
from ..vectorstore.store import RetrievedChunk
from ..config import settings

@dataclass
class RankedChunk:
    chunk_id: str
    text: str
    source_filename: str
    page_number: int
    element_type: str
    vector_score: float
    reranker_score: float

class CrossEncoderReranker:
    """
    Stage 2 reranker using BGE-Reranker-Base cross-encoder model.
    """

    def __init__(self):
        self.model_name = settings.RERANKER_MODEL
        self.model = CrossEncoder(self.model_name, device='cpu')
        self.min_score = settings.RERANKER_MIN_SCORE
        self.top_k = settings.RERANKER_TOP_K

    def rerank(self, query: str, candidates: List[RetrievedChunk]) -> List[RankedChunk]:
        """
        Re-scores and re-orders candidates for query.
        """
        if not candidates:
            return []

        # Prepare pairs for cross-encoder
        pairs = [[query, c.text] for c in candidates]
        
        # Get scores
        import torch
        scores = self.model.predict(pairs, activation_fct=torch.sigmoid)
        
        ranked_chunks = []
        for i, score in enumerate(scores):
            # Use a very low threshold to avoid complete failure
            if score >= 0.0001:
                ranked_chunks.append(RankedChunk(
                    chunk_id=candidates[i].chunk_id,
                    text=candidates[i].text,
                    source_filename=candidates[i].source_filename,
                    page_number=candidates[i].page_number,
                    element_type=candidates[i].element_type,
                    vector_score=candidates[i].similarity_score,
                    reranker_score=float(score)
                ))
        
        # Sort by reranker score descending
        ranked_chunks.sort(key=lambda x: x.reranker_score, reverse=True)
        
        # Keep top K
        return ranked_chunks[:self.top_k]
