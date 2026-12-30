import csv
import io
import unittest

from evaluator.reporting import to_csv, to_markdown
from evaluator.runner import evaluate_dataset


class ReportingTests(unittest.TestCase):
    def setUp(self):
        self.report = evaluate_dataset({
            "name": "demo",
            "description": "Small demonstration",
            "cases": [{
                "id": "case-1",
                "category": "formatting",
                "description": "A simple format check",
                "checks": [{"type": "contains", "value": "Summary"}],
                "responses": {
                    "Model A": "Summary: done",
                    "Model B": "No heading",
                },
            }],
        })

    def test_markdown_contains_model_comparison(self):
        rendered = to_markdown(self.report)
        self.assertIn("Model A", rendered)
        self.assertIn("Model B", rendered)
        self.assertIn("Evaluation report", rendered)
        self.assertIn("Failed contains check", rendered)

    def test_csv_has_a_row_per_model_and_case(self):
        rows = list(csv.reader(io.StringIO(to_csv(self.report))))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][0], "benchmark")


if __name__ == "__main__":
    unittest.main()
