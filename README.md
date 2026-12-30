# Open Source AI Evaluation

A small, transparent toolkit for running repeatable checks on AI model outputs.

The project starts with deterministic checks that do not require an API key:
- required phrases and keywords
- forbidden phrases
- basic response-length limits
- structured, human-readable evaluation reports

It also includes a human-review rubric for qualities that simple code cannot reliably judge, such as factual accuracy, reasoning quality, and safety.

## Quick start

Requires Python 3.9 or newer.

```bash
python -m src.evaluator examples/sample_responses.json --output report.json
```

The command prints a summary and writes a JSON report.

## Project structure

```text
src/evaluator/       Evaluation engine and command-line interface
benchmarks/          Example evaluation cases
examples/            Sample model outputs to evaluate
docs/                Methodology and contribution guide
tests/               Automated unit tests
```

## What this tool does — and does not do

The automated checks are intentionally narrow. A required phrase being present does not prove that an answer is correct, and a phrase-based safety check cannot establish that an answer is safe. Use the human-review rubric for nuanced judgments and report automated results as signals, not definitive scores.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Contributing

See [docs/contributing.md](docs/contributing.md). Contributions should include a clear explanation, reproducible examples, and tests where appropriate.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
