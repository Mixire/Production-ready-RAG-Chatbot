import nltk
import os
import numpy as np
from typing import List, Dict
from ..retrieval.reranker import RankedChunk
from ..vectorstore.embeddings import EmbeddingModel

class CitationEngine:
    """
    Maps each sentence in the LLM's answer back to its source chunk.
    """

    def __init__(self, embedding_model: EmbeddingModel):
        self.embedding_model = embedding_model
        # Use a local directory for nltk data to avoid permission issues
        nltk_data_path = os.path.join(os.getcwd(), "data", "nltk_data")
        os.makedirs(nltk_data_path, exist_ok=True)
        nltk.data.path.append(nltk_data_path)
        try:
            nltk.data.find('tokenizers/punkt', paths=[nltk_data_path])
        except LookupError:
            nltk.download('punkt', download_dir=nltk_data_path)
        # Also need punkt_tab in newer NLTK versions
        try:
            nltk.data.find('tokenizers/punkt_tab', paths=[nltk_data_path])
        except LookupError:
            nltk.download('punkt_tab', download_dir=nltk_data_path)

    def extract_citations(self, answer: str, context_chunks: List[RankedChunk]) -> List[Dict]:
        """
        Maps answer sentences to source chunks.
        """
        if not context_chunks:
            return []

        # Split answer into sentences
        sentences = nltk.sent_tokenize(answer)
        
        # Embed all context chunks
        chunk_texts = [c.text for c in context_chunks]
        chunk_embeddings = self.embedding_model.embed_documents(chunk_texts)
        
        citations = []
        for sentence in sentences:
            if len(sentence.strip()) < 10: # Skip very short sentences
                continue
                
            sentence_embedding = self.embedding_model.embed_query(sentence)
            
            # Compute cosine similarity
            similarities = [self._cosine_similarity(sentence_embedding, ce) for ce in chunk_embeddings]
            max_idx = np.argmax(similarities)
            max_score = similarities[max_idx]
            
            best_chunk = context_chunks[max_idx]
            
            confidence = "low"
            if max_score >= 0.7:
                confidence = "high"
            elif max_score >= 0.5:
                confidence = "medium"
                
            citations.append({
                "sentence": sentence,
                "source_filename": best_chunk.source_filename,
                "page_number": best_chunk.page_number,
                "chunk_text": best_chunk.text,
                "chunk_id": best_chunk.chunk_id,
                "citation_score": float(max_score),
                "citation_confidence": confidence
            })
            
        return citations

    def _cosine_similarity(self, v1, v2):
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        return dot_product / (norm_v1 * norm_v2)
