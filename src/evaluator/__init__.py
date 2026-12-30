"""Transparent, rule-based evaluation tools for AI model responses."""

from .runner import evaluate_case, evaluate_dataset

__all__ = ["evaluate_case", "evaluate_dataset"]
__version__ = "0.1.0"
