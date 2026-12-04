import tempfile
import unittest
from pathlib import Path

from scripts.check_content_metadata import (
    parse_frontmatter,
    validate,
)


class ContentMetadataTests(unittest.TestCase):
    def test_parses_required_fields(self):
        text = (
            "---\n"
            "title: Example\n"
            "audience: all\n"
            "platform: cross-platform\n"
            "difficulty: intermediate\n"
            "status: community-maintained\n"
            "source: community-preparation\n"
            "last_reviewed: 2026-12-04\n"
            "---\n\n"
            "# Example\n"
        )

        fields = parse_frontmatter(text)

        self.assertEqual(fields["title"], "Example")
        self.assertEqual(fields["status"], "community-maintained")

    def test_reports_missing_frontmatter(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            guide = root / "interviews" / "company-banks" / "product-based" / "Example"
            guide.mkdir(parents=True)
            (guide / "Example.md").write_text("# Example\n", encoding="utf-8")

            issues = validate(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("missing frontmatter", issues[0])

    def test_accepts_complete_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            guide = root / "interviews" / "company-banks" / "service-based" / "Example"
            guide.mkdir(parents=True)
            (guide / "Example.md").write_text(
                "---\n"
                "title: Example\n"
                "audience: all\n"
                "platform: cross-platform\n"
                "difficulty: intermediate\n"
                "status: verified\n"
                "source: official\n"
                "owner: mobile-team\n"
                "last_reviewed: 2026-12-04\n"
                "---\n\n"
                "# Example\n",
                encoding="utf-8",
            )

            self.assertEqual(validate(root), [])


if __name__ == "__main__":
    unittest.main()
