"""Command-line entry point: python -m src.evaluator DATASET.json"""

import argparse
import json
from pathlib import Path

from .runner import evaluate_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Run simple AI-output evaluations.")
    parser.add_argument("dataset", help="Path to a JSON dataset")
    parser.add_argument("--output", help="Optional path for a JSON report")
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    with dataset_path.open("r", encoding="utf-8") as handle:
        dataset = json.load(handle)

    report = evaluate_dataset(dataset)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    print(rendered)

    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(f"\nReport saved to {args.output}")


if __name__ == "__main__":
    main()
