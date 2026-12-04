import tempfile
import unittest
from pathlib import Path

from scripts.check_duplicate_content import find_duplicates, normalized_text


class DuplicateContentTests(unittest.TestCase):
    def test_normalizes_headings_links_and_code(self):
        text = "# Shared Topic\n```kotlin\nval x = 1\n```\nSee [guide](guide.md).\n"

        normalized = normalized_text(text)

        self.assertIn("shared topic", normalized)
        self.assertIn("guide", normalized)
        self.assertNotIn("kotlin", normalized)

    def test_finds_nearly_duplicate_guides(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.md").write_text("A" * 100 + " shared content " * 20)
            (root / "b.md").write_text("A" * 100 + " shared content " * 20)

            duplicates = find_duplicates(root, threshold=0.95)

            self.assertEqual(len(duplicates), 1)


if __name__ == "__main__":
    unittest.main()
