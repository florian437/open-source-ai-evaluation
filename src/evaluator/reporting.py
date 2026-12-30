"""Render evaluation results as Markdown or CSV."""

import csv
import io
from typing import Any, Dict


def _cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def to_markdown(report: Dict[str, Any]) -> str:
    """Create a readable Markdown comparison report."""
    lines = [
        "# Evaluation report",
        "",
        "**Benchmark:** {}".format(_cell(report.get("benchmark", "AI evaluation"))),
        "",
    ]
    if report.get("description"):
        lines.extend([_cell(report["description"]), ""])

    lines.extend([
        "## Model summary",
        "",
        "| Model | Score | Passed cases | Checks passed |",
        "|---|---:|---:|---:|",
    ])

    for model, summary in report.get("models", {}).items():
        score = (
            "{}%".format(summary["score_percent"])
            if summary["score_percent"] is not None else "Not scored"
        )
        lines.append("| {} | {} | {}/{} | {}/{} |".format(
            _cell(model),
            score,
            summary["passed_cases"],
            summary["case_count"],
            summary["passed_checks"],
            summary["total_checks"],
        ))

    lines.extend(["", "## Case results", ""])
    for case in report.get("results", []):
        lines.extend([
            "### {} — {}".format(
                _cell(case["case_id"]),
                _cell(case.get("category", "general")),
            ),
            "",
        ])
        if case.get("description"):
            lines.extend([_cell(case["description"]), ""])
        for model, result in case.get("models", {}).items():
            score = (
                "{}%".format(result["score_percent"])
                if result["score_percent"] is not None else "Not scored"
            )
            lines.append("- **{}:** {} ({}/{} checks passed)".format(
                _cell(model), score, result["passed_checks"], result["total_checks"]
            ))
            for check in result["checks"]:
                if not check["passed"]:
                    lines.append("  - Failed {} check: {}".format(
                        _cell(check["type"]), _cell(check["detail"])
                    ))
        lines.append("")

    lines.extend([
        "## Limitations",
        "",
        _cell(report.get("limitations", "")),
        "",
        "These results describe only the supplied responses and configured checks. "
        "They should not be treated as a general ranking of model quality.",
        "",
    ])
    return "\n".join(lines)


def to_csv(report: Dict[str, Any]) -> str:
    """Create one CSV row per model and test case."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow([
        "benchmark", "case_id", "category", "model",
        "passed", "passed_checks", "total_checks", "score_percent",
    ])
    for case in report.get("results", []):
        for model, result in case.get("models", {}).items():
            writer.writerow([
                report.get("benchmark", ""),
                case.get("case_id", ""),
                case.get("category", "general"),
                model,
                result.get("passed", False),
                result.get("passed_checks", 0),
                result.get("total_checks", 0),
                result.get("score_percent"),
            ])
    return buffer.getvalue()
