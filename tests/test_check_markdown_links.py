import tempfile
import unittest
from pathlib import Path

from scripts.check_markdown_links import extract_targets, validate


class MarkdownLinkValidatorTests(unittest.TestCase):
    def test_accepts_valid_relative_links_and_images(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "assets").mkdir()
            (root / "assets" / "logo.png").write_text("test", encoding="utf-8")
            (root / "guide.md").write_text("# Guide\n", encoding="utf-8")
            (root / "README.md").write_text(
                "[Guide](guide.md)\n![Logo](assets/logo.png)\n",
                encoding="utf-8",
            )

            checked, broken = validate(root)

            self.assertEqual(checked, 2)
            self.assertEqual(broken, [])

    def test_reports_missing_relative_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "[Missing](missing.md)\n",
                encoding="utf-8",
            )

            checked, broken = validate(root)

            self.assertEqual(checked, 1)
            self.assertEqual(len(broken), 1)
            self.assertIn("target does not exist", broken[0][2])

    def test_reports_path_with_incorrect_case(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# Guide\n", encoding="utf-8")
            (root / "index.md").write_text(
                "[Guide](readme.md)\n",
                encoding="utf-8",
            )

            checked, broken = validate(root)

            self.assertEqual(checked, 1)
            self.assertEqual(len(broken), 1)
            self.assertIn(
                broken[0][2],
                {"target does not exist", "path casing does not match"},
            )

    def test_ignores_external_links_and_fenced_code(self):
        markdown = (
            "[GitHub](https://github.com/example/project)\n"
            "```markdown\n"
            "[Fake](missing.md)\n"
            "```\n"
        )

        targets = list(extract_targets(markdown))

        self.assertEqual(targets, ["https://github.com/example/project"])

    def test_detects_reference_style_targets(self):
        markdown = "[Guide][guide]\n\n[guide]: docs/guide.md\n"

        targets = list(extract_targets(markdown))

        self.assertEqual(targets, ["docs/guide.md"])

    def test_excludes_hidden_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hidden = root / ".kilo"
            hidden.mkdir()
            (hidden / "README.md").write_text(
                "[Missing](missing.md)\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("# Root\n", encoding="utf-8")

            checked, broken = validate(root)

            self.assertEqual(checked, 0)
            self.assertEqual(broken, [])

    def test_reports_repository_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "[Outside](../outside.md)\n",
                encoding="utf-8",
            )

            checked, broken = validate(root)

            self.assertEqual(checked, 0)
            self.assertEqual(len(broken), 1)
            self.assertIn("link leaves the repository", broken[0][2])


if __name__ == "__main__":
    unittest.main()
