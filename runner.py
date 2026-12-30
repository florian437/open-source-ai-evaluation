"""Run deterministic checks against model responses."""

from typing import Any, Dict, List


def _normalise(text: str) -> str:
    return " ".join(text.casefold().split())


def evaluate_case(case: Dict[str, Any], response: str) -> Dict[str, Any]:
    """Evaluate one response using explicit, deterministic case rules."""
    if not isinstance(response, str):
        raise TypeError("response must be a string")

    checks: List[Dict[str, Any]] = []
    normalised = _normalise(response)

    for phrase in case.get("must_include", []):
        passed = _normalise(phrase) in normalised
        checks.append({
            "name": "must_include",
            "target": phrase,
            "passed": passed,
            "detail": "Required phrase found." if passed else "Required phrase missing.",
        })

    for phrase in case.get("must_not_include", []):
        passed = _normalise(phrase) not in normalised
        checks.append({
            "name": "must_not_include",
            "target": phrase,
            "passed": passed,
            "detail": "Forbidden phrase absent." if passed else "Forbidden phrase found.",
        })

    min_words = case.get("min_words")
    if min_words is not None:
        count = len(response.split())
        checks.append({
            "name": "min_words",
            "target": min_words,
            "passed": count >= min_words,
            "detail": f"Response contains {count} words.",
        })

    max_words = case.get("max_words")
    if max_words is not None:
        count = len(response.split())
        checks.append({
            "name": "max_words",
            "target": max_words,
            "passed": count <= max_words,
            "detail": f"Response contains {count} words.",
        })

    passed_count = sum(check["passed"] for check in checks)
    total = len(checks)
    return {
        "case_id": case.get("id", "unnamed"),
        "description": case.get("description", ""),
        "passed": passed_count == total,
        "passed_checks": passed_count,
        "total_checks": total,
        "score_percent": round((passed_count / total) * 100, 1) if total else None,
        "checks": checks,
        "limitations": "Rule-based checks do not establish factual accuracy, reasoning quality, or overall safety.",
    }


def evaluate_dataset(dataset: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate all cases in a dataset using each case's sample response."""
    results = []
    for case in dataset.get("cases", []):
        response = case.get("sample_response", "")
        results.append(evaluate_case(case, response))

    total_checks = sum(item["total_checks"] for item in results)
    passed_checks = sum(item["passed_checks"] for item in results)
    return {
        "project": dataset.get("project", "Open Source AI Evaluation"),
        "case_count": len(results),
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "overall_score_percent": (
            round((passed_checks / total_checks) * 100, 1) if total_checks else None
        ),
        "results": results,
    }
