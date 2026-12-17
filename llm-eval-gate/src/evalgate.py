"""Regression gate for LLM features.

Shipping a prompt/model change without evals is guessing. This module runs a
golden dataset through a candidate function, scores each case, and compares
against the current baseline to produce a ship / hold / rollback decision.
"""
from dataclasses import dataclass


@dataclass
class Case:
    name: str
    input: str
    expected: str
    mode: str = "contains"  # contains | exact


def score_case(case: Case, output: str) -> bool:
    if case.mode == "exact":
        return output.strip() == case.expected.strip()
    return case.expected.lower() in output.lower()


def run_eval(cases, fn):
    results = {c.name: score_case(c, fn(c.input)) for c in cases}
    passed = sum(results.values())
    return {"results": results, "passed": passed, "total": len(cases),
            "rate": passed / len(cases) if cases else 0.0}


def decide(baseline_rate: float, candidate_rate: float, min_rate=0.9, tolerance=0.0) -> str:
    """ship only if the candidate clears the floor and does not regress."""
    if candidate_rate < min_rate:
        return "hold:below-floor"
    if candidate_rate < baseline_rate - tolerance:
        return "rollback:regression"
    return "ship"
