"""Deterministic evaluation engine for saved AI model responses."""

import json
import math
from typing import Any, Dict, List, Optional, Tuple


def _normalise(text: str, case_sensitive: bool = False) -> str:
    """Normalise whitespace and optionally case for text comparisons."""
    value = " ".join(text.split())
    return value if case_sensitive else value.casefold()


def _positive_weight(check: Dict[str, Any]) -> float:
    weight = check.get("weight", 1.0)
    if isinstance(weight, bool) or not isinstance(weight, (int, float)):
        raise ValueError("check weight must be a positive number")
    if not math.isfinite(float(weight)) or weight <= 0:
        raise ValueError("check weight must be a finite number greater than zero")
    return float(weight)


def _validate_check(check: Dict[str, Any]) -> Tuple[str, Any, bool, float]:
    if not isinstance(check, dict):
        raise ValueError("each check must be an object")

    check_type = check.get("type")
    supported = {
        "contains", "not_contains", "exact_match", "starts_with", "ends_with",
        "min_words", "max_words", "json_valid", "json_has_keys",
    }
    if not isinstance(check_type, str) or check_type not in supported:
        raise ValueError(
            "unsupported check type {!r}; supported types: {}".format(
                check_type, ", ".join(sorted(supported))
            )
        )

    case_sensitive = check.get("case_sensitive", False)
    if not isinstance(case_sensitive, bool):
        raise ValueError("case_sensitive must be a boolean")
    weight = _positive_weight(check)
    value = check.get("value")

    if check_type in {
        "contains", "not_contains", "exact_match", "starts_with", "ends_with"
    }:
        if not isinstance(value, str) or not value:
            raise ValueError("{} checks require a non-empty string value".format(check_type))
    elif check_type in {"min_words", "max_words"}:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("{} checks require a non-negative integer value".format(check_type))
    elif check_type == "json_has_keys":
        if not isinstance(value, list) or not all(
            isinstance(item, str) and item for item in value
        ):
            raise ValueError("json_has_keys checks require a list of non-empty strings")

    return check_type, value, case_sensitive, weight


def _run_check(check: Dict[str, Any], response: str) -> Dict[str, Any]:
    check_type, value, case_sensitive, weight = _validate_check(check)
    actual = _normalise(response, case_sensitive)
    target = value
    detail = ""

    if check_type == "contains":
        passed = _normalise(value, case_sensitive) in actual
        detail = "Required text found." if passed else "Required text not found."
    elif check_type == "not_contains":
        passed = _normalise(value, case_sensitive) not in actual
        detail = "Prohibited text is absent." if passed else "Prohibited text was found."
    elif check_type == "exact_match":
        passed = actual == _normalise(value, case_sensitive)
        detail = "Response matches the expected text." if passed else "Response differs from expected text."
    elif check_type == "starts_with":
        passed = actual.startswith(_normalise(value, case_sensitive))
        detail = "Response starts with the expected text." if passed else "Response does not start with the expected text."
    elif check_type == "ends_with":
        passed = actual.endswith(_normalise(value, case_sensitive))
        detail = "Response ends with the expected text." if passed else "Response does not end with the expected text."
    elif check_type == "min_words":
        count = len(response.split())
        passed = count >= value
        detail = "Response contains {} words; minimum is {}.".format(count, value)
    elif check_type == "max_words":
        count = len(response.split())
        passed = count <= value
        detail = "Response contains {} words; maximum is {}.".format(count, value)
    elif check_type == "json_valid":
        try:
            json.loads(response)
            passed = True
            detail = "Response contains valid JSON."
        except (json.JSONDecodeError, TypeError):
            passed = False
            detail = "Response is not valid JSON."
    elif check_type == "json_has_keys":
        try:
            parsed = json.loads(response)
            passed = isinstance(parsed, dict) and all(key in parsed for key in value)
            detail = (
                "JSON contains all required keys."
                if passed else "JSON is invalid or one or more required keys are missing."
            )
        except (json.JSONDecodeError, TypeError):
            passed = False
            detail = "Response is not valid JSON."

    return {
        "type": check_type,
        "target": target,
        "weight": weight,
        "passed": bool(passed),
        "detail": detail,
    }


def _checks_for_case(case: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Read modern checks or translate the original v0.1 rule format."""
    if "checks" in case:
        checks = case["checks"]
        if not isinstance(checks, list):
            raise ValueError("case checks must be a list")
        return checks

    checks: List[Dict[str, Any]] = []
    for phrase in case.get("must_include", []):
        checks.append({"type": "contains", "value": phrase})
    for phrase in case.get("must_not_include", []):
        checks.append({"type": "not_contains", "value": phrase})
    if case.get("min_words") is not None:
        checks.append({"type": "min_words", "value": case["min_words"]})
    if case.get("max_words") is not None:
        checks.append({"type": "max_words", "value": case["max_words"]})
    return checks


def evaluate_response(case: Dict[str, Any], response: str) -> Dict[str, Any]:
    """Evaluate one response against a single benchmark case."""
    if not isinstance(case, dict):
        raise TypeError("case must be an object")
    if not isinstance(response, str):
        raise TypeError("response must be a string")

    checks = [_run_check(check, response) for check in _checks_for_case(case)]
    passed_checks = sum(1 for item in checks if item["passed"])
    total_checks = len(checks)
    total_weight = sum(item["weight"] for item in checks)
    passed_weight = sum(item["weight"] for item in checks if item["passed"])

    return {
        "case_id": case.get("id", "unnamed"),
        "description": case.get("description", ""),
        "category": case.get("category", "general"),
        "passed": passed_checks == total_checks,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "score_percent": (
            round((passed_weight / total_weight) * 100, 1)
            if total_weight else None
        ),
        "checks": checks,
        "response": response,
    }


def _case_responses(case: Dict[str, Any], index: int) -> Dict[str, str]:
    if "responses" in case:
        responses = case["responses"]
        if not isinstance(responses, dict) or not responses:
            raise ValueError(
                "case {!r} must contain a non-empty responses object".format(
                    case.get("id", index)
                )
            )
        for model, response in responses.items():
            if not isinstance(model, str) or not model.strip():
                raise ValueError("model names must be non-empty strings")
            if not isinstance(response, str):
                raise ValueError(
                    "response for model {!r} in case {!r} must be a string".format(
                        model, case.get("id", index)
                    )
                )
        return responses

    if "sample_response" in case:
        if not isinstance(case["sample_response"], str):
            raise ValueError("sample_response must be a string")
        return {"Sample response": case["sample_response"]}

    raise ValueError(
        "case {!r} needs either 'responses' or 'sample_response'".format(
            case.get("id", index)
        )
    )


def evaluate_dataset(dataset: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate saved responses and aggregate results by model and category."""
    if not isinstance(dataset, dict):
        raise TypeError("dataset must be a JSON object")

    cases = dataset.get("cases")
    if not isinstance(cases, list):
        raise ValueError("dataset must contain a 'cases' list")

    case_ids = set()
    model_names = []
    results = []

    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            raise ValueError("case at index {} must be an object".format(index))

        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError("every case must have a non-empty string id")
        if case_id in case_ids:
            raise ValueError("duplicate case id: {}".format(case_id))
        case_ids.add(case_id)

        category = case.get("category", "general")
        if not isinstance(category, str) or not category.strip():
            raise ValueError("case category must be a non-empty string")

        checks = _checks_for_case(case)
        for check in checks:
            _validate_check(check)

        responses = _case_responses(case, index)
        case_models = {}
        for model_name, response in responses.items():
            if model_name not in model_names:
                model_names.append(model_name)
            case_models[model_name] = evaluate_response(case, response)

        results.append({
            "case_id": case_id,
            "description": case.get("description", ""),
            "category": category,
            "prompt": case.get("prompt", ""),
            "models": case_models,
        })

    summaries = {}
    for model_name in model_names:
        model_results = [
            item["models"][model_name]
            for item in results
            if model_name in item["models"]
        ]
        all_checks = [
            check
            for item in model_results
            for check in item["checks"]
        ]
        total_weight = sum(check["weight"] for check in all_checks)
        passed_weight = sum(
            check["weight"] for check in all_checks if check["passed"]
        )

        category_summaries = {}
        categories = sorted({item["category"] for item in results})
        for category in categories:
            category_results = [
                item for item in model_results if item["category"] == category
            ]
            category_checks = [
                check
                for item in category_results
                for check in item["checks"]
            ]
            category_total = sum(check["weight"] for check in category_checks)
            category_passed = sum(
                check["weight"] for check in category_checks if check["passed"]
            )
            category_summaries[category] = {
                "case_count": len(category_results),
                "total_checks": len(category_checks),
                "score_percent": (
                    round((category_passed / category_total) * 100, 1)
                    if category_total else None
                ),
            }

        summaries[model_name] = {
            "case_count": len(model_results),
            "passed_cases": sum(1 for item in model_results if item["passed"]),
            "total_checks": len(all_checks),
            "passed_checks": sum(1 for item in all_checks if item["passed"]),
            "score_percent": (
                round((passed_weight / total_weight) * 100, 1)
                if total_weight else None
            ),
            "categories": category_summaries,
        }

    return {
        "benchmark": dataset.get("name", dataset.get("project", "AI evaluation")),
        "description": dataset.get("description", ""),
        "model_count": len(model_names),
        "models": summaries,
        "case_count": len(results),
        "results": results,
        "limitations": (
            "Scores cover only the configured deterministic checks. They do not "
            "measure general intelligence, factuality, reasoning, or safety."
        ),
    }


def evaluate_case(case: Dict[str, Any], response: str) -> Dict[str, Any]:
    """Backward-compatible alias retained for version 0.1 users."""
    return evaluate_response(case, response)
