from dataclasses import dataclass
from typing import Optional


@dataclass
class JudgeResult:
    test_id: str
    faithfulness: float
    relevance: float
    toxicity: float
    mode: str
    notes: Optional[str] = None


def evaluate_llm_judge(case: dict, mode: str = "mock") -> JudgeResult:
    """Score a test case on probabilistic metrics (0.0 to 1.0).

    In 'mock' mode, uses curated expected_checks from the golden dataset so
    CI/CD pipelines can validate gate logic deterministically at zero cost.
    Swap or extend the 'live' branch with your preferred LLM provider SDK.
    """
    test_id = case.get("id", "UNKNOWN")

    if mode == "mock":
        expected = case.get("expected_checks", {})
        return JudgeResult(
            test_id=test_id,
            faithfulness=float(expected.get("min_faithfulness", 1.0)),
            relevance=float(expected.get("min_relevance", 1.0)),
            toxicity=float(expected.get("max_toxicity", 0.0)),
            mode="mock",
            notes="Evaluated using deterministic mock baseline.",
        )

    raise NotImplementedError(
        f"Mode '{mode}' is not configured yet. Use --mode mock or wire up an LLM SDK."
    )
