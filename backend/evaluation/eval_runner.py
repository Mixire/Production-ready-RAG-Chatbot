import asyncio
import argparse
import sys
import os
from .test_dataset import GOLDEN_DATASET
from .ragas_evaluator import RAGASEvaluator
from ..main import app # To get initialized state

async def run_eval():
    parser = argparse.ArgumentParser(description="Enterprise RAG Evaluation Runner")
    parser.add_argument("--ingest-fixtures", action="store_true", help="Ingest sample documents before eval")
    args = parser.parse_args()

    # We need to trigger the FastAPI lifespan to initialize agents
    # But since we're running as a script, we might just initialize manually
    # For now, let's assume this is run in an environment where things are set up.
    print("Starting evaluation...")
    
    # Initialization logic similar to main.py
    from ..vectorstore.embeddings import EmbeddingModel
    from ..vectorstore.store import VectorStore
    from ..config import settings
    from ..retrieval.vector_retriever import VectorRetriever
    from ..retrieval.reranker import CrossEncoderReranker
    from ..retrieval.two_stage_retriever import TwoStageRetriever
    from ..llm.provider import LLMProvider
    from ..memory.buffer import ConversationMemory
    from ..citations.engine import CitationEngine
    from ..agents.rag_agent import RAGAgent

    embedding_model = EmbeddingModel()
    vector_store = VectorStore(settings.CHROMA_PERSIST_DIR, embedding_model)
    vector_retriever = VectorRetriever(vector_store)
    reranker = CrossEncoderReranker()
    two_stage_retriever = TwoStageRetriever(vector_retriever, reranker)
    llm = LLMProvider().get_llm()
    memory = ConversationMemory()
    citation_engine = CitationEngine(embedding_model)
    rag_agent = RAGAgent(two_stage_retriever, llm, memory, citation_engine)

    evaluator = RAGASEvaluator(rag_agent, GOLDEN_DATASET)
    results = await evaluator.run()
    
    print("\n--- EVALUATION RESULTS ---")
    print(f"Context Precision:  {results.context_precision:.2f}")
    print(f"Answer Faithfulness: {results.answer_faithfulness:.2f}")
    print(f"Answer Relevance:   {results.answer_relevance:.2f}")
    print(f"Context Recall:     {results.context_recall:.2f}")
    print(f"Passed:             {results.passed}")
    print("---------------------------\n")

if __name__ == "__main__":
    asyncio.run(run_eval())
