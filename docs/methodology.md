# Methodology

## What is measured

This project currently measures compliance with explicit, deterministic test rules. Supported checks include phrase presence or absence, exact text matching, prefix and suffix matching, word-count limits, JSON validity, and required JSON keys.

Each check can have a positive weight. A score is the sum of weights for passed checks divided by the sum of all configured check weights.

## Comparing models

The evaluator compares saved response text associated with user-defined model labels. It does not call model providers or verify which model produced a response. Use the same prompts, settings, and test conditions when collecting outputs for a fair comparison.

## Human review

Factual accuracy, relevance, reasoning quality, safety, and calibration need more than string matching. Use the [human-review rubric](review_rubric.md), record evidence, and keep human ratings separate from deterministic scores unless the combined method is explicitly documented.

## Reproducibility

A useful benchmark should publish its prompts, expected checks, response collection method, model/version labels, date, and known limitations. Avoid changing benchmark rules after seeing results without recording the change.

## Interpretation

A high score means that a response passed more of the checks that were written. It does not prove that the answer is correct, useful, unbiased, safe, or generally intelligent. Benchmark design strongly affects results.
