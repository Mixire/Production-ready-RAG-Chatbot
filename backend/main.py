import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .ingestion.parser import DocumentParser
from .ingestion.chunker import DocumentChunker
from .ingestion.metadata_extractor import MetadataExtractor
from .ingestion.pipeline import IngestionPipeline
from .vectorstore.embeddings import EmbeddingModel
from .vectorstore.store import VectorStore
from .retrieval.vector_retriever import VectorRetriever
from .retrieval.reranker import CrossEncoderReranker
from .retrieval.two_stage_retriever import TwoStageRetriever
from .llm.provider import LLMProvider
from .memory.buffer import ConversationMemory
from .citations.engine import CitationEngine
from .routing.router import SemanticQueryRouter
from .agents.rag_agent import RAGAgent
from .agents.calculation_agent import CalculationAgent
from .agents.summarization_agent import SummarizationAgent
from fastapi.staticfiles import StaticFiles
from .api.routes import query, ingest, documents, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Initializing Enterprise RAG System...")
    
    # Core Data Layer
    embedding_model = EmbeddingModel()
    vector_store = VectorStore(settings.CHROMA_PERSIST_DIR, embedding_model)
    
    # Ingestion
    parser = DocumentParser()
    chunker = DocumentChunker(settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
    metadata_extractor = MetadataExtractor()
    ingestion_pipeline = IngestionPipeline(parser, chunker, vector_store, metadata_extractor)
    
    # Retrieval
    vector_retriever = VectorRetriever(vector_store)
    reranker = CrossEncoderReranker()
    two_stage_retriever = TwoStageRetriever(vector_retriever, reranker)
    
    # LLM & Memory
    llm_provider = LLMProvider()
    llm = llm_provider.get_llm()
    memory = ConversationMemory()
    citation_engine = CitationEngine(embedding_model)
    
    # Routing & Agents
    router = SemanticQueryRouter(llm)
    rag_agent = RAGAgent(two_stage_retriever, llm, memory, citation_engine)
    calculation_agent = CalculationAgent(llm)
    summarization_agent = SummarizationAgent(vector_store, llm, memory)
    
    # Store in app state
    app.state.vector_store = vector_store
    app.state.ingestion_pipeline = ingestion_pipeline
    app.state.router = router
    app.state.rag_agent = rag_agent
    app.state.calculation_agent = calculation_agent
    app.state.summarization_agent = summarization_agent
    app.state.llm = llm
    app.state.memory = memory
    
    print(f"Startup complete. Total chunks in store: {vector_store.count()}")
    yield
    # Shutdown
    print("Shutting down...")

app = FastAPI(title="Enterprise Document Intelligence System", lifespan=lifespan)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(query.router, prefix="/api/v1", tags=["query"])
app.include_router(ingest.router, prefix="/api/v1", tags=["ingest"])
app.include_router(documents.router, prefix="/api/v1", tags=["documents"])
app.include_router(health.router, prefix="/api/v1", tags=["health"])

# Static files for document preview
os.makedirs("data/documents", exist_ok=True)
app.mount("/previews", StaticFiles(directory="data/documents"), name="previews")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.FASTAPI_HOST, port=settings.FASTAPI_PORT)
