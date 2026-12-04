import tempfile
import unittest
from pathlib import Path

from scripts.check_navigation import validate


class NavigationTests(unittest.TestCase):
    def test_accepts_folder_with_readme(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            guide = root / "career" / "leadership"
            guide.mkdir(parents=True)
            (guide / "README.md").write_text("# Leadership\n")
            (guide / "01_Guide.md").write_text("# Guide\n")

            self.assertEqual(validate(root), [])

    def test_reports_missing_readme(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent = root / "career"
            child = parent / "leadership"
            child.mkdir(parents=True)
            (parent / "README.md").write_text("# Career\n")
            (child / "01_Guide.md").write_text("# Guide\n")

            issues = validate(root)

            self.assertIn("career/leadership", issues)


if __name__ == "__main__":
    unittest.main()
