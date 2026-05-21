from fastapi import APIRouter, Request, HTTPException
from ..schemas import DocumentListResponse, DocumentListItem

router = APIRouter()

@router.get("/documents", response_model=DocumentListResponse)
async def list_documents(request: Request):
    vector_store = request.app.state.vector_store
    docs = vector_store.list_documents()
    total_chunks = vector_store.count()
    
    return DocumentListResponse(
        documents=[DocumentListItem(**d) for d in docs],
        total_chunks=total_chunks
    )

@router.delete("/documents/{filename}")
async def delete_document(filename: str, request: Request):
    ingestion_pipeline = request.app.state.ingestion_pipeline
    deleted_count = await ingestion_pipeline.delete_document(filename)
    
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")
        
    return {"deleted_chunks": deleted_count, "filename": filename}
