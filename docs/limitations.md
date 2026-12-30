# Limitations

This project is an early-stage evaluation utility. Its current automated checks are intentionally narrow and transparent.

- Phrase matching does not understand meaning, paraphrases, or context.
- Word counts use whitespace-separated tokens and are not linguistic word counts.
- Valid JSON can still contain incorrect or misleading information.
- Required JSON keys do not guarantee that the values are correct.
- A model score depends on the selected prompts, checks, weights, and supplied responses.
- The tool does not call model providers, validate model identity, or verify response collection settings.
- The tool does not independently measure factuality, reasoning, bias, helpfulness, or safety.

Scores should be described as results on a specific test set, not as universal model rankings. Use human review and external evidence for qualities that require semantic or factual judgment.
