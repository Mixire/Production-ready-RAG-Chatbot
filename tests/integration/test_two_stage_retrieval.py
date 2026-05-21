import pytest
import os
from backend.retrieval.vector_retriever import VectorRetriever
from backend.retrieval.reranker import CrossEncoderReranker
from backend.retrieval.two_stage_retriever import TwoStageRetriever
from backend.vectorstore.store import VectorStore
from backend.vectorstore.embeddings import EmbeddingModel
from backend.ingestion.pipeline import IngestionPipeline
from backend.ingestion.parser import DocumentParser
from backend.ingestion.chunker import DocumentChunker
from backend.ingestion.metadata_extractor import MetadataExtractor

@pytest.fixture
async def loaded_retriever():
    embedding_model = EmbeddingModel()
    test_db_dir = "./data/test_chroma_db_retrieval"
    if not os.path.exists("./data"):
        os.makedirs("./data")
    vector_store = VectorStore(test_db_dir, embedding_model)
    
    # Ingest something
    parser = DocumentParser()
    chunker = DocumentChunker()
    metadata_extractor = MetadataExtractor()
    pipeline = IngestionPipeline(parser, chunker, vector_store, metadata_extractor)
    await pipeline.ingest_bytes(b"Acetone flash point is -18C.", "acetone.txt")
    
    vector_retriever = VectorRetriever(vector_store)
    reranker = CrossEncoderReranker()
    return TwoStageRetriever(vector_retriever, reranker)

@pytest.mark.asyncio
async def test_two_stage_retrieval(loaded_retriever):
    retriever = loaded_retriever
    result = retriever.retrieve("What is acetone flash point?")
    
    assert result.vector_candidates_count > 0
    assert result.reranked_count > 0
    assert "Acetone" in result.formatted_context
    assert result.chunks[0].reranker_score > 0
