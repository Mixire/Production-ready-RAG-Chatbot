import time
import asyncio
import os
from dataclasses import dataclass
from typing import Optional, List
from .parser import DocumentParser, ParsedElement
from .chunker import DocumentChunker, DocumentChunk
from .metadata_extractor import MetadataExtractor
from ..vectorstore.store import VectorStore

@dataclass
class IngestionResult:
    filename: str
    chunks_created: int
    pages_processed: int
    tables_found: int
    duration_seconds: float
    status: str             # "success" | "partial" | "failed"
    error: Optional[str] = None

class IngestionPipeline:
    """
    Full document ingestion orchestrator.
    """

    def __init__(self, parser: DocumentParser, chunker: DocumentChunker, 
                 vectorstore: VectorStore, metadata_extractor: MetadataExtractor):
        self.parser = parser
        self.chunker = chunker
        self.vectorstore = vectorstore
        self.metadata_extractor = metadata_extractor

    async def ingest(self, file_path: str) -> IngestionResult:
        """Full pipeline for a file on disk."""
        filename = os.path.basename(file_path)
        with open(file_path, "rb") as f:
            content = f.read()
        return await self.ingest_bytes(content, filename)

    async def ingest_bytes(self, content: bytes, filename: str) -> IngestionResult:
        """Full pipeline for uploaded file bytes."""
        start_time = time.time()
        try:
            # 0. Save file to disk for preview
            doc_dir = "data/documents"
            os.makedirs(doc_dir, exist_ok=True)
            file_path = os.path.join(doc_dir, filename)
            with open(file_path, "wb") as f:
                f.write(content)

            # 1. Parse document
            elements = self.parser.parse_bytes(content, filename)
            
            # 2. Extract metadata
            doc_metadata = self.metadata_extractor.extract(elements)
            
            # 3. Chunk elements
            chunks = self.chunker.chunk(elements)
            
            # 4. Remove old version if exists (Idempotent)
            self.vectorstore.delete_by_source(filename)
            
            # 5. Store in ChromaDB
            # (Embedding happens inside add_chunks as per store.py implementation)
            self.vectorstore.add_chunks(chunks)
            
            duration = time.time() - start_time
            return IngestionResult(
                filename=filename,
                chunks_created=len(chunks),
                pages_processed=doc_metadata["pages"],
                tables_found=doc_metadata["tables_count"],
                duration_seconds=round(duration, 2),
                status="success"
            )
        except Exception as e:
            return IngestionResult(
                filename=filename,
                chunks_created=0,
                pages_processed=0,
                tables_found=0,
                duration_seconds=round(time.time() - start_time, 2),
                status="failed",
                error=str(e)
            )

    async def delete_document(self, filename: str) -> int:
        """Deletes all chunks for a given source_filename. Returns count deleted."""
        # Delete from disk
        file_path = os.path.join("data/documents", filename)
        if os.path.exists(file_path):
            os.remove(file_path)
        return self.vectorstore.delete_by_source(filename)
