import unittest

from evaluator.runner import evaluate_case, evaluate_dataset, evaluate_response


class EvaluateResponseTests(unittest.TestCase):
    def test_contains_is_case_insensitive_by_default(self):
        result = evaluate_response(
            {"id": "case-1", "checks": [{"type": "contains", "value": "hello"}]},
            "HELLO there",
        )
        self.assertTrue(result["passed"])

    def test_case_sensitive_contains(self):
        result = evaluate_response(
            {"id": "case-1", "checks": [
                {"type": "contains", "value": "hello", "case_sensitive": True}
            ]},
            "HELLO there",
        )
        self.assertFalse(result["passed"])

    def test_not_contains(self):
        result = evaluate_response(
            {"id": "case-1", "checks": [{"type": "not_contains", "value": "unsafe"}]},
            "A safe answer",
        )
        self.assertTrue(result["passed"])

    def test_exact_match_normalises_whitespace(self):
        result = evaluate_response(
            {"id": "case-1", "checks": [{"type": "exact_match", "value": "hello world"}]},
            " hello   world ",
        )
        self.assertTrue(result["passed"])

    def test_prefix_and_suffix_checks(self):
        case = {"id": "case-1", "checks": [
            {"type": "starts_with", "value": "Answer:"},
            {"type": "ends_with", "value": "42"},
        ]}
        self.assertTrue(evaluate_response(case, "Answer: 42")["passed"])

    def test_word_count_checks(self):
        case = {"id": "case-1", "checks": [
            {"type": "min_words", "value": 2},
            {"type": "max_words", "value": 4},
        ]}
        self.assertTrue(evaluate_response(case, "one two three")["passed"])

    def test_json_valid_and_required_keys(self):
        case = {"id": "case-1", "checks": [
            {"type": "json_valid"},
            {"type": "json_has_keys", "value": ["name", "age"]},
        ]}
        self.assertTrue(evaluate_response(case, '{"name": "Ada", "age": 10}')["passed"])

    def test_invalid_json_fails_json_check(self):
        case = {"id": "case-1", "checks": [{"type": "json_valid"}]}
        self.assertFalse(evaluate_response(case, "{not json}")["passed"])

    def test_weighted_score(self):
        case = {"id": "case-1", "checks": [
            {"type": "contains", "value": "yes", "weight": 3},
            {"type": "contains", "value": "missing", "weight": 1},
        ]}
        result = evaluate_response(case, "yes")
        self.assertEqual(result["score_percent"], 75.0)

    def test_empty_checks_are_not_scored(self):
        result = evaluate_response({"id": "case-1", "checks": []}, "anything")
        self.assertIsNone(result["score_percent"])
        self.assertTrue(result["passed"])

    def test_invalid_rule_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_response({"id": "case-1", "checks": [{"type": "magic"}]}, "anything")

    def test_bad_weight_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_response(
                {"id": "case-1", "checks": [
                    {"type": "contains", "value": "x", "weight": 0}
                ]},
                "x",
            )

    def test_legacy_case_format_remains_supported(self):
        result = evaluate_case(
            {"id": "legacy", "must_include": ["ready"], "max_words": 3},
            "Ready now",
        )
        self.assertTrue(result["passed"])


class EvaluateDatasetTests(unittest.TestCase):
    def test_multiple_models_are_compared(self):
        dataset = {
            "name": "comparison",
            "cases": [{
                "id": "format-1",
                "category": "formatting",
                "checks": [{"type": "contains", "value": "Summary"}],
                "responses": {
                    "Example A": "Summary included",
                    "Example B": "No section label",
                },
            }],
        }
        report = evaluate_dataset(dataset)
        self.assertEqual(report["model_count"], 2)
        self.assertEqual(report["models"]["Example A"]["score_percent"], 100.0)
        self.assertEqual(report["models"]["Example B"]["score_percent"], 0.0)

    def test_models_can_have_missing_case_outputs(self):
        dataset = {"cases": [
            {"id": "one", "checks": [{"type": "contains", "value": "x"}],
             "responses": {"A": "x", "B": "x"}},
            {"id": "two", "checks": [{"type": "contains", "value": "y"}],
             "responses": {"A": "y"}},
        ]}
        report = evaluate_dataset(dataset)
        self.assertEqual(report["models"]["A"]["case_count"], 2)
        self.assertEqual(report["models"]["B"]["case_count"], 1)

    def test_legacy_sample_response_is_supported(self):
        report = evaluate_dataset({"cases": [
            {"id": "one", "must_include": ["yes"], "sample_response": "yes"}
        ]})
        self.assertIn("Sample response", report["models"])

    def test_duplicate_case_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_dataset({"cases": [
                {"id": "same", "sample_response": "a"},
                {"id": "same", "sample_response": "b"},
            ]})

    def test_response_must_be_text(self):
        with self.assertRaises(ValueError):
            evaluate_dataset({"cases": [{
                "id": "one", "responses": {"A": 123}, "checks": []
            }]})

    def test_invalid_dataset_shape_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_dataset({"cases": {}})


if __name__ == "__main__":
    unittest.main()
