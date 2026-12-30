"""Command-line interface for running AI output evaluations."""

import argparse
import json
from pathlib import Path
from typing import Optional, Sequence

from .reporting import to_csv, to_markdown
from .runner import evaluate_dataset


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-eval",
        description="Evaluate saved AI responses with transparent benchmark checks.",
    )
    parser.add_argument("dataset", type=Path, help="Path to an evaluation JSON file")
    parser.add_argument(
        "--format",
        choices=("json", "markdown", "csv"),
        default="json",
        help="Report format (default: json)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional output file; prints to the terminal when omitted",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
        report = evaluate_dataset(dataset)
    except FileNotFoundError:
        parser.error("Dataset file not found: {}".format(args.dataset))
    except json.JSONDecodeError as exc:
        parser.error(
            "Invalid JSON in {} at line {}, column {}".format(
                args.dataset, exc.lineno, exc.colno
            )
        )
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))

    if args.format == "markdown":
        rendered = to_markdown(report)
    elif args.format == "csv":
        rendered = to_csv(report)
    else:
        rendered = json.dumps(report, indent=2, ensure_ascii=False)

    if args.output:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                rendered + ("" if rendered.endswith("\n") else "\n"),
                encoding="utf-8",
            )
        except OSError as exc:
            parser.error("Could not write report to {}: {}".format(args.output, exc))
        print("Report saved to {}".format(args.output))
    else:
        print(rendered)

    return 0
