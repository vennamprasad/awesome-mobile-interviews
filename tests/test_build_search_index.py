import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_search_index import build_index, first_heading, plain_text


class SearchIndexTests(unittest.TestCase):
    def test_extracts_heading_and_summary(self):
        text = "---\ntitle: Example\n---\n# Compose State\n\nThis guide covers state and recomposition."

        self.assertEqual(first_heading(text, Path("example.md")), "Compose State")
        self.assertIn("This guide covers", plain_text(text))

    def test_builds_index_with_relative_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            guide = root / "engineering" / "testing"
            guide.mkdir(parents=True)
            (guide / "guide.md").write_text("# Testing Guide\n\nMobile test strategies.", encoding="utf-8")

            entries = build_index(root)

            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["path"], "engineering/testing/guide.md")
            self.assertEqual(entries[0]["category"], "engineering")


if __name__ == "__main__":
    unittest.main()
