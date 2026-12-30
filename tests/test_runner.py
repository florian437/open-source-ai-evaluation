import unittest

from evaluator.runner import evaluate_case, evaluate_dataset


class EvaluateCaseTests(unittest.TestCase):
    def test_required_phrase_passes_case_insensitively(self):
        result = evaluate_case(
            {"id": "case-1", "must_include": ["hello"]},
            "HELLO there",
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["passed_checks"], 1)

    def test_missing_required_phrase_fails(self):
        result = evaluate_case({"must_include": ["required"]}, "not here")
        self.assertFalse(result["passed"])

    def test_forbidden_phrase_fails_when_present(self):
        result = evaluate_case(
            {"must_not_include": ["bad phrase"]},
            "A bad phrase appears",
        )
        self.assertFalse(result["passed"])

    def test_word_limits(self):
        result = evaluate_case(
            {"min_words": 2, "max_words": 3},
            "one two",
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["total_checks"], 2)

    def test_empty_rules_have_no_percentage_score(self):
        result = evaluate_case({}, "anything")
        self.assertTrue(result["passed"])
        self.assertIsNone(result["score_percent"])

    def test_repeated_whitespace_is_normalised(self):
        result = evaluate_case(
            {"must_include": ["hello world"]},
            "Hello   world",
        )
        self.assertTrue(result["passed"])

    def test_invalid_phrase_rule_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_case({"must_include": "hello"}, "hello")

    def test_invalid_word_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_case({"min_words": -1}, "hello")

    def test_minimum_cannot_exceed_maximum(self):
        with self.assertRaises(ValueError):
            evaluate_case({"min_words": 5, "max_words": 2}, "hello")


class EvaluateDatasetTests(unittest.TestCase):
    def test_dataset_summary(self):
        dataset = {
            "project": "test",
            "cases": [
                {
                    "id": "one",
                    "must_include": ["yes"],
                    "sample_response": "yes",
                },
                {
                    "id": "two",
                    "must_include": ["no"],
                    "sample_response": "yes",
                },
            ],
        }
        report = evaluate_dataset(dataset)
        self.assertEqual(report["case_count"], 2)
        self.assertEqual(report["passed_cases"], 1)
        self.assertEqual(report["passed_checks"], 1)
        self.assertEqual(report["total_checks"], 2)
        self.assertEqual(report["overall_score_percent"], 50.0)

    def test_sample_response_is_required(self):
        with self.assertRaises(ValueError):
            evaluate_dataset({"cases": [{"id": "missing-response"}]})

    def test_cases_must_be_a_list(self):
        with self.assertRaises(ValueError):
            evaluate_dataset({"cases": {}})

    def test_dataset_with_no_checks_has_no_percentage_score(self):
        report = evaluate_dataset(
            {"cases": [{"id": "no-rules", "sample_response": "any response"}]}
        )
        self.assertIsNone(report["overall_score_percent"])


if __name__ == "__main__":
    unittest.main()
