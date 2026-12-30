import json
import tempfile
import unittest
from pathlib import Path

from evaluator.cli import main


class CliTests(unittest.TestCase):
    def test_cli_writes_markdown_report(self):
        dataset = {
            "name": "cli test",
            "cases": [{
                "id": "one",
                "checks": [{"type": "contains", "value": "hello"}],
                "responses": {"Example": "hello there"},
            }],
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "dataset.json"
            target = Path(temp_dir) / "reports" / "report.md"
            source.write_text(json.dumps(dataset), encoding="utf-8")
            self.assertEqual(
                main([str(source), "--format", "markdown", "--output", str(target)]),
                0,
            )
            self.assertIn("Evaluation report", target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
