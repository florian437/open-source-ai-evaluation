# Methodology

## 1. Deterministic checks

The evaluator currently supports four rule types:

- `must_include`: the response must contain each listed phrase.
- `must_not_include`: the response must not contain any listed phrase.
- `min_words`: the response must contain at least this many whitespace-separated words.
- `max_words`: the response must contain no more than this many whitespace-separated words.

Phrase matching ignores case and collapses repeated whitespace. It does not perform semantic matching.

## 2. Human review

Some qualities cannot be reliably assessed with simple string rules. Reviewers should separately assess factual accuracy, relevance, reasoning quality, safety, and uncertainty calibration. See [the review rubric](review_rubric.md).

## 3. Scores

A case score is the percentage of its configured checks that passed. The dataset score is the percentage of all configured checks that passed across all cases.

Cases with no configured checks have no percentage score. The aggregate score is also `null` when the dataset contains no checks.

## 4. Limitations

These scores are narrow measurements of explicit rules. A phrase being present does not prove that a claim is true. A phrase being absent does not prove that an answer is safe or appropriate. Publish the exact test cases and limitations alongside any results.

The benchmark JSON files contain reusable case definitions. To run them, provide a `sample_response` string for each case in an evaluation dataset.
