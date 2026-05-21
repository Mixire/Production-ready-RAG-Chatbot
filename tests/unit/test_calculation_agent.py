import pytest
from unittest.mock import MagicMock
from backend.agents.calculation_agent import CalculationAgent

@pytest.mark.asyncio
async def test_calculation_agent_basic(mock_llm):
    agent = CalculationAgent(llm=mock_llm)
    mock_llm.ainvoke.return_value.content = "result = 2 + 2"
    
    response = await agent.calculate("What is 2 + 2?")
    assert "4" in response.answer
    assert response.route_used == "CALCULATION"

@pytest.mark.asyncio
async def test_calculation_agent_security(mock_llm):
    agent = CalculationAgent(llm=mock_llm)
    # Mock LLM trying to do something malicious
    mock_llm.ainvoke.return_value.content = "import os\nos.system('ls')"
    
    response = await agent.calculate("List my files")
    assert "safely" in response.answer
    assert "not allowed" in response.answer
