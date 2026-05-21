import re
import time
from dataclasses import dataclass
from typing import Optional
from .route_definitions import RouteType

@dataclass
class RoutingDecision:
    route: RouteType
    query: str
    method_used: str
    confidence: float
    latency_ms: float

class SemanticQueryRouter:
    """
    Classifies user queries into RouteType.
    """

    CALCULATION_KEYWORDS = [
        "calculate", "compute", "formula", "equation", "multiply", 
        "divide", "square root", "sqrt", "percentage of", "ratio of"
    ]

    SUMMARIZE_KEYWORDS = [
        "summarize", "summary", "overview", "tldr", "key findings"
    ]

    CHITCHAT_PATTERNS = [
        r"^(hi|hello|hey|thanks|thank you|bye|goodbye)[\.\!\?]?$",
        r"^what (can|do) you",
    ]

    def __init__(self, llm):
        self.llm = llm

    async def route(self, query: str) -> RoutingDecision:
        t0 = time.perf_counter()
        query_lower = query.lower().strip()
        
        # 1. Heuristic Check
        # Chitchat
        for pattern in self.CHITCHAT_PATTERNS:
            if re.match(pattern, query_lower):
                return self._decision(RouteType.CHITCHAT, query, "heuristic", 1.0, t0)
        
        # Summarize
        if any(kw in query_lower for kw in self.SUMMARIZE_KEYWORDS):
            return self._decision(RouteType.SUMMARIZE, query, "heuristic", 1.0, t0)
            
        # Calculation
        if any(kw in query_lower for kw in self.CALCULATION_KEYWORDS):
            return self._decision(RouteType.CALCULATION, query, "heuristic", 1.0, t0)

        # 2. LLM Fallback
        try:
            prompt = (
                "Classify the following user query into exactly one of these categories: "
                "VECTOR_SEARCH, CALCULATION, SUMMARIZE, CHITCHAT.\n\n"
                "GUIDELINES:\n"
                "- VECTOR_SEARCH: Use for factual questions that can be answered from a document. "
                "Examples: 'What is the flash point?', 'How many grams are allowed?', 'Is this safe?'. "
                "Most technical questions belong here.\n"
                "- CALCULATION: Use ONLY for math problems requiring computation, units conversion, "
                "or applying formulas to given numbers. Example: 'Convert 100F to C', 'What is 15% of 200?'.\n"
                "- SUMMARIZE: Use when the user wants a high-level overview of the entire document.\n"
                "- CHITCHAT: Use for greetings, thanks, or meta-questions.\n\n"
                f"Query: {query}\n\n"
                "Category (reply with ONLY the category name):"
            )
            response = await self.llm.ainvoke(prompt)
            # Handle both ChatModel and LLM outputs
            content = response.content if hasattr(response, 'content') else str(response)
            route_str = content.strip().upper()
            
            # Clean up potential extra text
            for rt in RouteType:
                if rt.value in route_str:
                    return self._decision(rt, query, "llm_classification", 0.9, t0)
            
            # Default to VECTOR_SEARCH
            return self._decision(RouteType.VECTOR_SEARCH, query, "llm_classification", 0.5, t0)
        except Exception:
            # Safe fallback
            return self._decision(RouteType.VECTOR_SEARCH, query, "fallback", 0.3, t0)

    def _decision(self, route, query, method, confidence, t0):
        return RoutingDecision(
            route=route,
            query=query,
            method_used=method,
            confidence=confidence,
            latency_ms=(time.perf_counter() - t0) * 1000
        )
