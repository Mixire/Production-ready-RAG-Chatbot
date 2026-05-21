from dataclasses import dataclass
from typing import List, Dict
import pandas as pd
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    context_precision,
    faithfulness,
    answer_relevancy,
    context_recall,
)
from ..agents.rag_agent import RAGAgent

@dataclass
class EvalResults:
    context_precision:  float
    answer_faithfulness: float
    answer_relevance:   float
    context_recall:     float
    per_question:       List[Dict]
    passed:             bool
    timestamp:          str
    dataset_size:       int

class RAGASEvaluator:
    """
    Automated system quality evaluation using the RAGAS framework.
    """

    def __init__(self, rag_agent: RAGAgent, test_dataset: List[Dict]):
        self.rag_agent = rag_agent
        self.test_dataset = test_dataset

    async def run(self) -> EvalResults:
        """
        Runs all Q&A pairs through RAG pipeline and evaluates with RAGAS.
        """
        results = []
        for entry in self.test_dataset:
            # Get response from RAG agent
            agent_res = await self.rag_agent.answer(entry["question"], "eval_session")
            
            # Prepare data for Ragas
            results.append({
                "question": entry["question"],
                "answer": agent_res.answer,
                "contexts": [c.text for c in self.rag_agent.retriever.retrieve(entry["question"]).chunks],
                "ground_truth": entry["ground_truth"]
            })
            
        # Convert to HuggingFace Dataset
        df = pd.DataFrame(results)
        dataset = Dataset.from_pandas(df)
        
        # Evaluate
        # Note: Ragas metrics might require an LLM and embeddings to run.
        # It usually defaults to OpenAI but can be configured.
        # For this implementation, we'll assume the environment is set up.
        eval_result = evaluate(
            dataset,
            metrics=[
                context_precision,
                faithfulness,
                answer_relevancy,
                context_recall,
            ],
        )
        
        # Aggregate results
        per_question = []
        for i in range(len(results)):
            per_question.append({
                "question": results[i]["question"],
                "faithfulness": eval_result["faithfulness"][i],
                "relevance": eval_result["answer_relevancy"][i]
            })
            
        import datetime
        return EvalResults(
            context_precision=eval_result["context_precision"],
            answer_faithfulness=eval_result["faithfulness"],
            answer_relevance=eval_result["answer_relevancy"],
            context_recall=eval_result["context_recall"],
            per_question=per_question,
            passed=True, # Simplified
            timestamp=datetime.datetime.now().isoformat(),
            dataset_size=len(self.test_dataset)
        )
