from fastapi import APIRouter, Request, UploadFile, File, HTTPException
from ..schemas import IngestResponse

router = APIRouter()

@router.post("/ingest", response_model=IngestResponse)
async def ingest_document(request: Request, file: UploadFile = File(...)):
    """
    Document ingestion endpoint.
    """
    if not file.filename.lower().endswith(('.pdf', '.docx', '.txt')):
        raise HTTPException(status_code=400, detail="Unsupported file type. Allowed: pdf, docx, txt")
        
    ingestion_pipeline = request.app.state.ingestion_pipeline
    
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="File is empty")
        
    result = await ingestion_pipeline.ingest_bytes(content, file.filename)
    
    if result.status == "failed":
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {result.error}")
        
    return IngestResponse(
        filename=result.filename,
        chunks_created=result.chunks_created,
        pages_processed=result.pages_processed,
        tables_found=result.tables_found,
        duration_seconds=result.duration_seconds,
        status=result.status
    )
