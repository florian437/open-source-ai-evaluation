"""Command-line interface for running an evaluation dataset."""

import argparse
import json
from pathlib import Path
from typing import Optional, Sequence

from .runner import evaluate_dataset


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-eval",
        description="Run transparent, rule-based checks on AI model responses.",
    )
    parser.add_argument("dataset", type=Path, help="Path to a JSON dataset")
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path for saving the JSON evaluation report",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        dataset_text = args.dataset.read_text(encoding="utf-8")
        dataset = json.loads(dataset_text)
        report = evaluate_dataset(dataset)
    except FileNotFoundError:
        parser.error(f"Dataset file not found: {args.dataset}")
    except json.JSONDecodeError as exc:
        parser.error(
            f"Invalid JSON in {args.dataset} at line {exc.lineno}, column {exc.colno}"
        )
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))

    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    print(rendered)

    if args.output:
        try:
            args.output.write_text(rendered + "\n", encoding="utf-8")
        except OSError as exc:
            parser.error(f"Could not write report to {args.output}: {exc}")
        print(f"\nReport saved to {args.output}")

    return 0
