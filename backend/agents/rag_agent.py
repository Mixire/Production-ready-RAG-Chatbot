from dataclasses import dataclass
from typing import List, Dict, Any
from ..retrieval.two_stage_retriever import TwoStageRetriever
from ..memory.buffer import ConversationMemory
from ..citations.engine import CitationEngine

@dataclass
class AgentResponse:
    answer: str
    citations: List[Dict]
    route_used: str
    retrieval_metadata: Dict[str, Any]

class RAGAgent:
    """
    Core RAG QA agent. Handles VECTOR_SEARCH route.
    """

    def __init__(self, retriever: TwoStageRetriever,
                 llm, memory: ConversationMemory,
                 citation_engine: CitationEngine):
        self.retriever = retriever
        self.llm = llm
        self.memory = memory
        self.citation_engine = citation_engine

    async def answer(self, query: str, session_id: str) -> AgentResponse:
        # 1. Retrieve context
        retrieval_result = self.retriever.retrieve(query)
        
        if retrieval_result.reranked_count == 0:
            return AgentResponse(
                answer="I could not find relevant information in the documents for this query.",
                citations=[],
                route_used="VECTOR_SEARCH",
                retrieval_metadata={
                    "vector_candidates": retrieval_result.vector_candidates_count,
                    "reranked_count": 0
                }
            )

        # 2. Get history
        history = self.memory.get_history_string(session_id)
        
        # 3. Build prompt
        system_prompt = (
            "You are a technical assistant. Answer the user's question STRICTLY from the provided context.\n"
            "If the context does not contain the answer, say: 'This information is not found in the provided documents.'\n"
            "Do NOT use any prior knowledge outside the context.\n\n"
            f"Context:\n{retrieval_result.formatted_context}\n\n"
            f"Chat History:\n{history}\n"
        )
        
        # 4. Call LLM
        # Using a simple prompt format for now.
        full_prompt = f"{system_prompt}\nHuman: {query}\nAssistant:"
        response = await self.llm.ainvoke(full_prompt)
        answer = response.content if hasattr(response, 'content') else str(response)
        
        # 5. Extract citations
        citations = self.citation_engine.extract_citations(answer, retrieval_result.chunks)
        
        # 6. Store in memory
        self.memory.add_exchange(session_id, query, answer)
        
        return AgentResponse(
            answer=answer,
            citations=citations,
            route_used="VECTOR_SEARCH",
            retrieval_metadata={
                "vector_candidates": retrieval_result.vector_candidates_count,
                "reranked_count": retrieval_result.reranked_count,
                "top_reranker_score": retrieval_result.chunks[0].reranker_score if retrieval_result.chunks else 0
            }
        )
