import pytest
from backend.routing.route_definitions import RouteType

@pytest.mark.asyncio
async def test_heuristic_routing_calculation(router):
    decision = await router.route("calculate 15% of 340 kg")
    assert decision.route == RouteType.CALCULATION
    assert decision.method_used == "heuristic"

@pytest.mark.asyncio
async def test_heuristic_routing_summarize(router):
    decision = await router.route("summarize the hazards section")
    assert decision.route == RouteType.SUMMARIZE
    assert decision.method_used == "heuristic"

@pytest.mark.asyncio
async def test_heuristic_routing_chitchat(router):
    decision = await router.route("hello")
    assert decision.route == RouteType.CHITCHAT
    assert decision.method_used == "heuristic"

@pytest.mark.asyncio
async def test_llm_routing_vector_search(router, mock_llm):
    # Mock LLM response
    mock_llm.ainvoke.return_value.content = "VECTOR_SEARCH"
    
    decision = await router.route("What is the flash point of acetone?")
    assert decision.route == RouteType.VECTOR_SEARCH
    assert decision.method_used == "llm_classification"
