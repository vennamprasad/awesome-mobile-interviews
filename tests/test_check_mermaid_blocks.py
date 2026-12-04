import tempfile
import unittest
from pathlib import Path

from scripts.check_mermaid_blocks import extract_blocks, validate


class MermaidBlockTests(unittest.TestCase):
    def test_extracts_supported_and_empty_blocks(self):
        markdown = "```mermaid\nflowchart LR\nA-->B\n```\n"

        self.assertEqual(len(extract_blocks(markdown)), 1)

    def test_reports_malformed_header(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "guide.md").write_text(
                "```mermaid\ngantt\nTitle: Example\n```\n",
                encoding="utf-8",
            )

            checked, issues = validate(root)

            self.assertEqual(checked, 1)
            self.assertEqual(len(issues), 1)
            self.assertIn("unsupported or malformed", issues[0][2])


if __name__ == "__main__":
    unittest.main()
