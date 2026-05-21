import ast
import math
import statistics
from typing import Dict, Any
from .rag_agent import AgentResponse

class CalculationAgent:
    """
    Handles CALCULATION route. Executes safe Python math expressions.
    """

    ALLOWED_MODULES = {"math", "statistics"}
    ALLOWED_FUNCTIONS = {
        "sqrt": math.sqrt,
        "log": math.log,
        "exp": math.exp,
        "pow": math.pow,
        "mean": statistics.mean,
        "print": print,
    }

    def __init__(self, llm):
        self.llm = llm

    async def calculate(self, query: str) -> AgentResponse:
        # 1. Ask LLM to generate Python code
        prompt = (
            "You are a mathematical assistant. Convert the user's request into a single Python expression or "
            "a short block of Python code that calculates the result. Use only the 'math' or 'statistics' modules.\n"
            "Assign the final result to a variable named 'result'.\n\n"
            "CRITICAL: If the query is NOT a mathematical calculation or unit conversion, "
            "reply ONLY with the text: 'NOT_A_CALCULATION'\n\n"
            f"Query: {query}\n\n"
            "Python Code (reply ONLY with code or 'NOT_A_CALCULATION'):"
        )
        response = await self.llm.ainvoke(prompt)
        code = response.content if hasattr(response, 'content') else str(response)
        code = code.strip().strip("```python").strip("```").strip()

        if "NOT_A_CALCULATION" in code:
             return AgentResponse(
                answer="ERROR: Not a mathematical query.",
                citations=[],
                route_used="CALCULATION",
                retrieval_metadata={"error_type": "invalid_intent"}
            )

        try:
            # 2. Safety check
            self._safety_check(code)
            
            # 3. Execute sandboxed
            result_val = self._execute_sandboxed(code)
            
            # 4. Formulate answer
            answer = f"The calculation result is: {result_val}"
            
            return AgentResponse(
                answer=answer,
                citations=[],
                route_used="CALCULATION",
                retrieval_metadata={}
            )
        except Exception as e:
            return AgentResponse(
                answer=f"Sorry, I couldn't perform that calculation safely. Error: {str(e)}",
                citations=[],
                route_used="CALCULATION",
                retrieval_metadata={}
            )

    def _safety_check(self, code: str):
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                # Allow only math and statistics
                for alias in node.names:
                    if alias.name not in self.ALLOWED_MODULES:
                        raise SecurityError(f"Importing {alias.name} is not allowed.")
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id not in self.ALLOWED_FUNCTIONS and node.func.id not in ["print"]:
                         # Check if it's from math or statistics
                         pass
            elif isinstance(node, ast.Attribute):
                # e.g., math.sqrt
                pass
            # Block builtins like open, eval, exec
            if isinstance(node, ast.Name) and node.id in ["open", "eval", "exec", "__import__"]:
                raise SecurityError(f"Function {node.id} is not allowed.")

    def _execute_sandboxed(self, code: str) -> Any:
        local_vars = {"math": math, "statistics": statistics}
        # Inject allowed functions
        for name, func in self.ALLOWED_FUNCTIONS.items():
            local_vars[name] = func
            
        # Execute the code
        # Note: In a real production system, this should be even more isolated (e.g., separate process)
        exec(code, {"__builtins__": {}}, local_vars)
        
        return local_vars.get("result", "Calculation completed but no 'result' variable found.")

class SecurityError(Exception):
    pass
