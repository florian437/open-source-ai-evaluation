# Open Source AI Evaluation

[![Tests](https://github.com/florian437/open-source-ai-evaluation/actions/workflows/tests.yml/badge.svg)](https://github.com/florian437/open-source-ai-evaluation/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)

A lightweight, transparent toolkit for evaluating and comparing saved AI model responses with repeatable benchmark checks.

## Why this project?

AI model comparisons are useful only when the tests are clear and repeatable. This project helps developers apply the same checks to responses from multiple models, inspect failures, and export reports.

The evaluator works locally and does not require an API key. It compares response text that you provide; it does not contact model providers.

## Features

- Compare saved responses from multiple model labels in one dataset.
- Check phrase inclusion and exclusion, exact matches, prefixes, and suffixes.
- Validate JSON responses and required JSON keys.
- Enforce minimum and maximum word counts.
- Apply optional weights to individual checks.
- Export results as JSON, Markdown, or CSV.
- Explore reports in a free, static browser dashboard.
- Run automated tests with GitHub Actions.

## Quick start

Requires Python 3.9 or newer.

Install from the repository root:

    python -m pip install -e .

Run the included demonstration:

    ai-eval examples/model_comparison.json

Create a Markdown report:

    ai-eval examples/model_comparison.json --format markdown --output reports/comparison.md

Export results as CSV:

    ai-eval examples/model_comparison.json --format csv --output reports/comparison.csv

Run the tests:

    python -m unittest discover -s tests -v

## Interactive dashboard

Open the [dashboard](https://florian437.github.io/open-source-ai-evaluation/) to inspect the synthetic example or load your own JSON report.

Create a report for the dashboard:

    ai-eval examples/model_comparison.json --format json --output reports/comparison.json

Then choose that file in the dashboard. The page processes the report in your browser and does not upload it. See the [dashboard guide](docs/dashboard.md) for setup and usage.

To publish the dashboard for the first time, select Settings → Pages → Deploy from a branch, choose main and /docs, then save. This is a one-time setting for the public repository.

## Example comparison

The repository includes [a synthetic comparison dataset](examples/model_comparison.json). Its example responses are invented to demonstrate the report format. They are not results from real AI models and must not be presented as such.

To compare real systems, collect responses to the same prompts under documented settings, add them to the dataset, and run the evaluator.

## Project structure

    src/evaluator/              Evaluation engine, reports, and CLI
    benchmarks/                 Reusable benchmark templates
    examples/                   Synthetic demo dataset
    docs/                       Methodology, dashboard, and guidance
    tests/                      Automated unit tests
    .github/workflows/          Continuous integration
    pyproject.toml               Python package configuration

## Documentation

- [Dataset format](docs/dataset-format.md)
- [Methodology](docs/methodology.md)
- [Human-review rubric](docs/review_rubric.md)
- [Limitations](docs/limitations.md)
- [Dashboard guide](docs/dashboard.md)
- [Contribution guide](docs/contributing.md)
- [Roadmap](docs/roadmap.md)

## Important limitations

The score measures only the configured checks. Phrase matching does not understand meaning, and valid JSON does not prove factual correctness. This tool does not independently evaluate intelligence, factuality, reasoning, bias, or safety. Read the [limitations](docs/limitations.md) before interpreting results.

## Contributing

Issues and pull requests are welcome. Please include reproducible examples and tests. See [the contribution guide](docs/contributing.md).
