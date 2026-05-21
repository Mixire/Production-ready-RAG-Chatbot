import time
from fastapi import APIRouter, Request, HTTPException
from ..schemas import QueryRequest, QueryResponse, Citation
from ...routing.route_definitions import RouteType

router = APIRouter()

@router.post("/query", response_model=QueryResponse)
async def query_document(request: QueryRequest, fast_request: Request):
    t0 = time.perf_counter()
    
    router_obj = fast_request.app.state.router
    rag_agent = fast_request.app.state.rag_agent
    calc_agent = fast_request.app.state.calculation_agent
    sum_agent = fast_request.app.state.summarization_agent
    llm = fast_request.app.state.llm
    memory = fast_request.app.state.memory

    # 1. Route query
    decision = await router_obj.route(request.query)
    
    agent_response = None
    
    # 2. Dispatch to appropriate agent
    if decision.route == RouteType.VECTOR_SEARCH:
        agent_response = await rag_agent.answer(request.query, request.session_id)
    elif decision.route == RouteType.CALCULATION:
        agent_response = await calc_agent.calculate(request.query)
        # Fallback if calculation agent determines it's not a calculation
        if "ERROR: Not a mathematical query." in agent_response.answer:
            agent_response = await rag_agent.answer(request.query, request.session_id)
    elif decision.route == RouteType.SUMMARIZE:
        agent_response = await sum_agent.summarize(request.query, request.session_id, request.source_filename)
    elif decision.route == RouteType.CHITCHAT:
        # Direct LLM response for chitchat
        history = memory.get_history_string(request.session_id)
        prompt = f"System: You are a helpful technical assistant.\nHistory:\n{history}\nHuman: {request.query}\nAssistant:"
        res = await llm.ainvoke(prompt)
        answer = res.content if hasattr(res, 'content') else str(res)
        memory.add_exchange(request.session_id, request.query, answer)
        from ...agents.rag_agent import AgentResponse
        agent_response = AgentResponse(
            answer=answer,
            citations=[],
            route_used="CHITCHAT",
            retrieval_metadata={}
        )

    if not agent_response:
        raise HTTPException(status_code=500, detail="Failed to process query")

    latency = (time.perf_counter() - t0) * 1000
    
    return QueryResponse(
        answer=agent_response.answer,
        session_id=request.session_id,
        route_used=agent_response.route_used,
        citations=[Citation(**c) for c in agent_response.citations],
        retrieval_metadata=agent_response.retrieval_metadata,
        latency_ms=round(latency, 2)
    )
