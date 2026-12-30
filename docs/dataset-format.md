# Dataset format

The evaluator accepts UTF-8 JSON files with a top-level `name`, optional `description`, and a `cases` array.

## Example

```json
{
  "name": "My benchmark",
  "description": "A short description of the evaluation.",
  "cases": [
    {
      "id": "format-001",
      "category": "instruction-following",
      "description": "Check the requested response format.",
      "prompt": "Use the headings Summary and Next steps.",
      "checks": [
        {"type": "contains", "value": "Summary"},
        {"type": "contains", "value": "Next steps", "weight": 2}
      ],
      "responses": {
        "Model A": "Summary: ... Next steps: ...",
        "Model B": "Here is an answer."
      }
    }
  ]
}
```

Every case needs a unique, non-empty `id`. Each response value must be text. Model names are labels supplied by the dataset author; the evaluator does not contact model providers.

## Supported check types

| Type | Value | Meaning |
|---|---|---|
| `contains` | string | Response includes the text |
| `not_contains` | string | Response does not include the text |
| `exact_match` | string | Normalised response equals the text |
| `starts_with` | string | Response begins with the text |
| `ends_with` | string | Response ends with the text |
| `min_words` | integer | Response meets a minimum word count |
| `max_words` | integer | Response stays within a word limit |
| `json_valid` | omitted | Response parses as JSON |
| `json_has_keys` | list of strings | JSON object contains all listed keys |

Phrase checks are case-insensitive by default. Set `"case_sensitive": true` to make them case-sensitive.

Every check can have a positive numeric `weight`. A model's score is the total weight of passed checks divided by the total configured weight.

## Multiple models

Put one response per model name in the `responses` object for each case. This allows offline comparison of saved answers. A model may be missing a response for a case; only cases with a supplied response are included in that model's score.

## Legacy format

The original `sample_response`, `must_include`, `must_not_include`, `min_words`, and `max_words` fields remain supported for compatibility with version 0.1 datasets.
