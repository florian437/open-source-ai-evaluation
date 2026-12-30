"""Transparent, rule-based evaluation tools for AI model responses."""

from .runner import evaluate_case, evaluate_dataset, evaluate_response
from .reporting import to_csv, to_markdown

__all__ = [
    "evaluate_case",
    "evaluate_dataset",
    "evaluate_response",
    "to_csv",
    "to_markdown",
]
__version__ = "0.2.0"
