import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.ingestion.parser import DocumentParser
from backend.ingestion.chunker import DocumentChunker
from backend.routing.router import SemanticQueryRouter

@pytest.fixture
def mock_llm():
    llm = MagicMock()
    llm.ainvoke = AsyncMock()
    return llm

@pytest.fixture
def parser():
    return DocumentParser()

@pytest.fixture
def chunker():
    return DocumentChunker(chunk_size=512, chunk_overlap=64)

@pytest.fixture
def router(mock_llm):
    return SemanticQueryRouter(llm=mock_llm)
