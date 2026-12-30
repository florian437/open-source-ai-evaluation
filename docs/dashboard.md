# Interactive dashboard

The project includes a free, static browser dashboard. It does not call AI providers, need an API key, or send uploaded reports to a server.

## Enable the public website once

The repository is public, so GitHub Pages is available on the free GitHub plan. The connected GitHub integration cannot change the Pages setting itself, so enable it once:

1. Open the repository on GitHub and select Settings.
2. Open Pages under Code and automation.
3. Under Build and deployment, choose Deploy from a branch.
4. Choose branch main and folder /docs, then save.

GitHub will publish the dashboard at:

https://florian437.github.io/open-source-ai-evaluation/

The first publication can take a few minutes. Future changes to the docs folder are published automatically.

## Create a report

Install the project from the repository root:

    python -m pip install -e .

Run the evaluator and save a JSON report:

    ai-eval examples/model_comparison.json --format json --output reports/comparison.json

You can also use:

    python -m evaluator examples/model_comparison.json --format json --output reports/comparison.json

Open the dashboard and choose the generated comparison.json file.

## What the dashboard shows

- Overall weighted scores for each model label.
- Per-category scores.
- The number of passed checks and cases.
- Individual test cases, check outcomes, and saved response text.
- Search and filters for categories and failed cases.

## Privacy and interpretation

The report is read in your browser. The dashboard does not upload it. The public demo is synthetic and clearly labelled as an example. Model names are labels supplied by the dataset author, not independently verified identities.

Scores measure only the deterministic checks in the dataset. They are not a general ranking of AI quality and do not establish factual accuracy, reasoning, fairness, or safety. See the [methodology](methodology.md) and [limitations](limitations.md).
