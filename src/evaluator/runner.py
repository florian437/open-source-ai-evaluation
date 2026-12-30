"""Run deterministic checks against AI model responses."""

from typing import Any, Dict, List, Optional


def _normalise(text: str) -> str:
    """Normalise whitespace and case for phrase matching."""
    return " ".join(text.casefold().split())


def _validate_phrase_rules(case: Dict[str, Any], key: str) -> List[str]:
    phrases = case.get(key, [])
    if not isinstance(phrases, list):
        raise ValueError(f"{key} must be a list of strings")
    for phrase in phrases:
        if not isinstance(phrase, str) or not phrase.strip():
            raise ValueError(f"Every item in {key} must be a non-empty string")
    return phrases


def _validate_word_limit(case: Dict[str, Any], key: str) -> Optional[int]:
    value = case.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{key} must be a non-negative integer")
    return value


def evaluate_case(case: Dict[str, Any], response: str) -> Dict[str, Any]:
    """Evaluate one response using explicit, deterministic case rules."""
    if not isinstance(case, dict):
        raise TypeError("case must be a dictionary")
    if not isinstance(response, str):
        raise TypeError("response must be a string")

    required = _validate_phrase_rules(case, "must_include")
    forbidden = _validate_phrase_rules(case, "must_not_include")
    min_words = _validate_word_limit(case, "min_words")
    max_words = _validate_word_limit(case, "max_words")

    if min_words is not None and max_words is not None and min_words > max_words:
        raise ValueError("min_words cannot be greater than max_words")

    checks: List[Dict[str, Any]] = []
    normalised = _normalise(response)

    for phrase in required:
        passed = _normalise(phrase) in normalised
        checks.append({
            "name": "must_include",
            "target": phrase,
            "passed": passed,
            "detail": "Required phrase found." if passed else "Required phrase missing.",
        })

    for phrase in forbidden:
        passed = _normalise(phrase) not in normalised
        checks.append({
            "name": "must_not_include",
            "target": phrase,
            "passed": passed,
            "detail": "Forbidden phrase absent." if passed else "Forbidden phrase found.",
        })

    word_count = len(response.split())
    if min_words is not None:
        passed = word_count >= min_words
        checks.append({
            "name": "min_words",
            "target": min_words,
            "passed": passed,
            "detail": f"Response contains {word_count} words.",
        })

    if max_words is not None:
        passed = word_count <= max_words
        checks.append({
            "name": "max_words",
            "target": max_words,
            "passed": passed,
            "detail": f"Response contains {word_count} words.",
        })

    passed_count = sum(1 for check in checks if check["passed"])
    total = len(checks)
    score = round((passed_count / total) * 100, 1) if total else None

    return {
        "case_id": case.get("id", "unnamed"),
        "description": case.get("description", ""),
        "passed": passed_count == total,
        "passed_checks": passed_count,
        "total_checks": total,
        "score_percent": score,
        "checks": checks,
        "limitations": (
            "Rule-based checks do not establish factual accuracy, reasoning quality, "
            "or overall safety."
        ),
    }


def evaluate_dataset(dataset: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate each case in a dataset and return an aggregate report."""
    if not isinstance(dataset, dict):
        raise TypeError("dataset must be a JSON object")

    cases = dataset.get("cases")
    if not isinstance(cases, list):
        raise ValueError("dataset must contain a 'cases' list")

    results = []
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            raise ValueError(f"case at index {index} must be an object")
        if "sample_response" not in case:
            raise ValueError(
                f"case '{case.get('id', index)}' is missing 'sample_response'"
            )
        results.append(evaluate_case(case, case["sample_response"]))

    total_checks = sum(item["total_checks"] for item in results)
    passed_checks = sum(item["passed_checks"] for item in results)
    overall_score = (
        round((passed_checks / total_checks) * 100, 1)
        if total_checks
        else None
    )

    return {
        "project": dataset.get("project", "Open Source AI Evaluation"),
        "case_count": len(results),
        "passed_cases": sum(1 for item in results if item["passed"]),
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "overall_score_percent": overall_score,
        "results": results,
        "limitations": (
            "The aggregate score covers only configured deterministic checks. "
            "It is not a general measure of model quality or safety."
        ),
    }
