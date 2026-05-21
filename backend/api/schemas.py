from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# REQUEST SCHEMAS

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000,
                       description="The user's question")
    session_id: str = Field(..., description="UUID for conversation session")
    source_filename: Optional[str] = Field(None,
                       description="Limit search to specific document")

# RESPONSE SCHEMAS

class Citation(BaseModel):
    sentence: str
    source_filename: str
    page_number: int
    chunk_text: str
    chunk_id: str
    citation_score: float
    citation_confidence: str        # "high" | "medium" | "low"

class QueryResponse(BaseModel):
    answer: str
    session_id: str
    route_used: str
    citations: List[Citation]
    retrieval_metadata: Dict[str, Any]
    latency_ms: float

class IngestResponse(BaseModel):
    filename: str
    chunks_created: int
    pages_processed: int
    tables_found: int
    duration_seconds: float
    status: str
    error: Optional[str] = None

class DocumentListItem(BaseModel):
    filename: str
    chunk_count: int
    ingested_at: str

class DocumentListResponse(BaseModel):
    documents: List[DocumentListItem]
    total_chunks: int

class HealthResponse(BaseModel):
    status: str                     # "healthy" | "degraded"
    chroma_connected: bool
    embedding_model_loaded: bool
    reranker_model_loaded: bool
    total_chunks: int
    version: str
