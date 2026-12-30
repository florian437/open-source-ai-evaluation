# Open Source AI Evaluation

A lightweight, transparent toolkit for running repeatable checks on AI model outputs.

The project provides deterministic checks that run locally and do not require an API key:

- Required phrases and prohibited phrases
- Minimum and maximum response word counts
- Per-check results and JSON reports
- A human-review rubric for qualities that simple rules cannot judge reliably

## Quick start

Requires Python 3.9 or newer.

Install the project from the repository root:

```bash
python -m pip install -e .
```

Evaluate the included example responses:

```bash
ai-eval examples/sample_responses.json --output report.json
```

You can also run the command as a Python module:

```bash
python -m evaluator examples/sample_responses.json
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

The test suite also runs automatically on pushes and pull requests through GitHub Actions.

## Project structure

```text
src/evaluator/              Evaluation engine and command-line interface
benchmarks/                 Reusable evaluation case definitions
examples/                   Example responses that can be evaluated
docs/                       Methodology, review rubric and contribution guide
tests/                      Automated unit tests
.github/workflows/          Continuous integration
pyproject.toml              Python project configuration
```

## Supported checks

Each evaluation case can define:

- `must_include`: phrases that must appear in the response
- `must_not_include`: phrases that must not appear
- `min_words`: minimum number of whitespace-separated words
- `max_words`: maximum number of whitespace-separated words

See [the example dataset](examples/sample_responses.json) for a runnable dataset and [the benchmark definitions](benchmarks/instruction_following.json) for reusable test cases.

## Important limitations

These checks are deliberately narrow. Finding a required phrase does not prove that a response is correct. A phrase-based check cannot determine whether a response is safe, fair, or well-reasoned. Scores represent only the configured mechanical checks.

For factual accuracy, relevance, reasoning quality, safety, and uncertainty calibration, use the [human-review rubric](docs/review_rubric.md). Record evidence and reviewer notes rather than treating subjective ratings as objective measurements.

## Contributing

See [CONTRIBUTING](docs/contributing.md) for how to report issues and propose changes.
