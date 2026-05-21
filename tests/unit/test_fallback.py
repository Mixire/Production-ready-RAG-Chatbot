import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.routing.route_definitions import RouteType

@pytest.mark.asyncio
async def test_calculation_fallback_to_rag(mock_llm):
    # This test verifies that if the calculation agent identifies a query 
    # as non-mathematical, it can be handled.
    # Note: The actual fallback happens in the API route, 
    # but here we test the agent's signal.
    from backend.agents.calculation_agent import CalculationAgent
    agent = CalculationAgent(llm=mock_llm)
    
    mock_llm.ainvoke.return_value.content = "NOT_A_CALCULATION"
    
    response = await agent.calculate("What is the capital of France?")
    assert "ERROR: Not a mathematical query." in response.answer
    assert response.retrieval_metadata["error_type"] == "invalid_intent"
