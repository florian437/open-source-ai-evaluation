import unittest

from src.evaluator.runner import evaluate_case, evaluate_dataset


class EvaluateCaseTests(unittest.TestCase):
    def test_required_phrase_passes_case_insensitively(self):
        result = evaluate_case({"id": "a", "must_include": ["hello"]}, "HELLO there")
        self.assertTrue(result["passed"])
        self.assertEqual(result["passed_checks"], 1)

    def test_missing_phrase_fails(self):
        result = evaluate_case({"must_include": ["required"]}, "not here")
        self.assertFalse(result["passed"])

    def test_forbidden_phrase_fails_when_present(self):
        result = evaluate_case({"must_not_include": ["bad phrase"]}, "A bad phrase appears")
        self.assertFalse(result["passed"])

    def test_word_limits(self):
        result = evaluate_case({"min_words": 2, "max_words": 3}, "one two")
        self.assertTrue(result["passed"])
        self.assertEqual(result["total_checks"], 2)

    def test_empty_rules_have_no_score(self):
        result = evaluate_case({}, "anything")
        self.assertIsNone(result["score_percent"])


class DatasetTests(unittest.TestCase):
    def test_dataset_summary(self):
        dataset = {
            "project": "test",
            "cases": [
                {"id": "one", "must_include": ["yes"], "sample_response": "yes"},
                {"id": "two", "must_include": ["no"], "sample_response": "yes"},
            ],
        }
        report = evaluate_dataset(dataset)
        self.assertEqual(report["case_count"], 2)
        self.assertEqual(report["passed_checks"], 1)
        self.assertEqual(report["total_checks"], 2)


if __name__ == "__main__":
    unittest.main()
