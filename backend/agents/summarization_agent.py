import asyncio
from typing import Optional
from .rag_agent import AgentResponse
from ..vectorstore.store import VectorStore
from ..memory.buffer import ConversationMemory

class SummarizationAgent:
    """
    Handles SUMMARIZE route. Summarizes entire document or specific sections.
    """

    def __init__(self, vector_store: VectorStore, llm,
                 memory: ConversationMemory):
        self.vector_store = vector_store
        self.llm = llm
        self.memory = memory

    async def summarize(self, query: str,
                        session_id: str,
                        source_filename: Optional[str] = None) -> AgentResponse:
        # 1. Fetch chunks for the document
        # If source_filename is None, we need to pick one or ask.
        # For simplicity, we'll list documents and pick the most recent if not provided.
        if not source_filename:
            docs = self.vector_store.list_documents()
            if not docs:
                return AgentResponse(
                    answer="No documents found to summarize.",
                    citations=[],
                    route_used="SUMMARIZE",
                    retrieval_metadata={}
                )
            # Pick most recent
            docs.sort(key=lambda x: x["ingested_at"], reverse=True)
            source_filename = docs[0]["filename"]

        # Get all chunks for this doc
        # ChromaDB doesn't have a direct "get all by metadata" that returns documents easily in one call 
        # without potentially hitting limits, but we'll try to get them.
        results = self.vector_store.collection.get(
            where={"source_filename": source_filename},
            include=["documents"]
        )
        chunks = results["documents"]
        
        if not chunks:
            return AgentResponse(
                answer=f"Could not find any content for document: {source_filename}",
                citations=[],
                route_used="SUMMARIZE",
                retrieval_metadata={}
            )

        # 2. Map Phase: Summarize chunk batches
        batch_size = 10
        chunk_batches = [chunks[i:i + batch_size] for i in range(0, len(chunks), batch_size)]
        
        map_tasks = []
        for batch in chunk_batches:
            batch_text = "\n".join(batch)
            prompt = f"Summarize the following section of a technical document:\n\n{batch_text}\n\nSummary:"
            map_tasks.append(self.llm.ainvoke(prompt))
        
        map_results = await asyncio.gather(*map_tasks)
        mini_summaries = [r.content if hasattr(r, 'content') else str(r) for r in map_results]
        
        # 3. Reduce Phase: Final summary
        combined_summaries = "\n".join(mini_summaries)
        reduce_prompt = (
            "Combine the following partial summaries into a single, coherent, "
            "comprehensive summary of the entire document. Focus on key hazards, "
            "specifications, and protocols.\n\n"
            f"{combined_summaries}\n\n"
            "Final Summary:"
        )
        
        final_response = await self.llm.ainvoke(reduce_prompt)
        final_summary = final_response.content if hasattr(final_response, 'content') else str(final_response)
        
        # 4. Store in memory
        self.memory.add_exchange(session_id, query, final_summary)
        
        return AgentResponse(
            answer=final_summary,
            citations=[], # Summaries don't typically have single-sentence citations
            route_used="SUMMARIZE",
            retrieval_metadata={"source_document": source_filename, "chunks_summarized": len(chunks)}
        )
