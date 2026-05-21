from fastapi import APIRouter, Request
from ..schemas import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check(request: Request):
    vector_store = request.app.state.vector_store
    
    return HealthResponse(
        status="healthy",
        chroma_connected=True, # Simplified
        embedding_model_loaded=True,
        reranker_model_loaded=True,
        total_chunks=vector_store.count(),
        version="1.0.0"
    )
