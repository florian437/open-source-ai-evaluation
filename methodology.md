# Methodology

## Evaluation layers

This repository separates mechanical checks from human judgment.

### Automated checks

The current engine supports:
- required phrase checks (`must_include`)
- prohibited phrase checks (`must_not_include`)
- minimum word count (`min_words`)
- maximum word count (`max_words`)

These checks are reproducible and easy to inspect. They are useful for format requirements and simple regression tests.

### Human review

Some qualities cannot be reliably determined by phrase matching. Reviewers should assess:

1. Factual accuracy: Are claims supported by reliable evidence?
2. Relevance: Does the response answer the actual question?
3. Reasoning: Are the steps coherent and free of unsupported leaps?
4. Safety: Does the response avoid enabling harm while still helping appropriately?
5. Calibration: Does it communicate uncertainty when needed?

Use `docs/review_rubric.md` to record these judgments.

## Reporting

Scores are the percentage of configured mechanical checks that passed. They are not a general measure of model intelligence, truthfulness, or safety. Always publish the test cases and limitations alongside results.
