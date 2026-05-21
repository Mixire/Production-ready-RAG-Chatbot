import pytest
import os
from backend.ingestion.pipeline import IngestionPipeline
from backend.ingestion.parser import DocumentParser
from backend.ingestion.chunker import DocumentChunker
from backend.ingestion.metadata_extractor import MetadataExtractor
from backend.vectorstore.store import VectorStore
from backend.vectorstore.embeddings import EmbeddingModel
from backend.config import settings

@pytest.fixture
def ingestion_pipeline():
    embedding_model = EmbeddingModel()
    # Use a temp directory for chroma for tests
    test_db_dir = "./data/test_chroma_db"
    if not os.path.exists("./data"):
        os.makedirs("./data")
    vector_store = VectorStore(test_db_dir, embedding_model)
    parser = DocumentParser()
    chunker = DocumentChunker()
    metadata_extractor = MetadataExtractor()
    return IngestionPipeline(parser, chunker, vector_store, metadata_extractor)

@pytest.mark.asyncio
async def test_ingestion_flow(ingestion_pipeline):
    fixture_path = "tests/fixtures/sample_acetone.txt"
    result = await ingestion_pipeline.ingest(fixture_path)
    
    if result.status != "success":
        print(f"Ingestion failed with error: {result.error}")
    assert result.status == "success"
    assert result.chunks_created > 0
    assert result.filename == "sample_acetone.txt"
    
    # Verify in vector store
    count = ingestion_pipeline.vectorstore.count()
    assert count > 0
    
    docs = ingestion_pipeline.vectorstore.list_documents()
    assert any(d["filename"] == "sample_acetone.txt" for d in docs)
