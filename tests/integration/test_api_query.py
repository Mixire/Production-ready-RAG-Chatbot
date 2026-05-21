import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, AsyncMock
from backend.main import app
from backend.routing.route_definitions import RouteType

@pytest.fixture
def client():
    # We need to mock the state in the app
    app.state.router = AsyncMock()
    app.state.rag_agent = AsyncMock()
    app.state.calculation_agent = AsyncMock()
    app.state.summarization_agent = AsyncMock()
    app.state.memory = MagicMock()
    app.state.vector_store = MagicMock()
    
    with TestClient(app) as c:
        yield c

def test_api_health(client):
    app.state.vector_store.count.return_value = 10
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["total_chunks"] == 10

def test_api_query_vector_search(client):
    # Mock router decision
    app.state.router.route.return_value = MagicMock(route=RouteType.VECTOR_SEARCH)
    
    # Mock rag agent response
    from backend.agents.rag_agent import AgentResponse
    app.state.rag_agent.answer.return_value = AgentResponse(
        answer="The flash point is -18C.",
        citations=[{
            "sentence": "The flash point is -18C.",
            "source_filename": "acetone.txt",
            "page_number": 1,
            "chunk_text": "...",
            "chunk_id": "1",
            "citation_score": 0.9,
            "citation_confidence": "high"
        }],
        route_used="VECTOR_SEARCH",
        retrieval_metadata={"vector_candidates": 20, "reranked_count": 5}
    )
    
    response = client.post("/api/v1/query", json={
        "query": "What is the flash point?",
        "session_id": "test-session"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "The flash point is -18C."
    assert data["route_used"] == "VECTOR_SEARCH"
    assert len(data["citations"]) == 1
