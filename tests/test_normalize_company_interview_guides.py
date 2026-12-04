import tempfile
import unittest
from pathlib import Path

from scripts.normalize_company_interview_guides import (
    company_frontmatter,
    display_name,
    guide_template,
    has_frontmatter,
    is_placeholder,
    normalize,
)


class CompanyInterviewGuideNormalizationTests(unittest.TestCase):
    def test_detects_placeholder_template(self):
        self.assertTrue(is_placeholder("# Example\n- [ ] Question 1\n"))
        self.assertFalse(is_placeholder("# Example\n- Real interview preparation\n"))

    def test_normalizes_only_placeholder_guides(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            placeholder = root / "interviews" / "company-banks" / "product-based" / "Example"
            placeholder.mkdir(parents=True)
            guide = placeholder / "Example.md"
            guide.write_text(
                "# Example Interview Preparation\n- [ ] Question 1\n",
                encoding="utf-8",
            )
            expanded = root / "interviews" / "company-banks" / "product-based" / "Google"
            expanded.mkdir(parents=True)
            expanded_guide = expanded / "Google.md"
            expanded_guide.write_text(
                "# Google Mobile Interview Preparation\n> Expanded guide\n",
                encoding="utf-8",
            )

            count, changed = normalize(root, True)

            self.assertEqual(count, 2)
            self.assertIn(guide, changed)
            self.assertIn(expanded_guide, changed)
            self.assertIn("Community-maintained preparation outline", guide.read_text())
            self.assertIn("Expanded guide", expanded_guide.read_text())
            self.assertTrue(has_frontmatter(expanded_guide.read_text()))

    def test_template_links_to_repository_guides(self):
        text = guide_template("Example", "product-based")

        self.assertIn("Product-Based", text)
        self.assertIn("Mobile system design hub", text)
        self.assertIn("STAR framework", text)

    def test_display_name_normalization(self):
        self.assertEqual(display_name(Path("PhonePe")), "PhonePe")
        self.assertEqual(display_name(Path("UST")), "UST")

    def test_company_frontmatter_includes_review_metadata(self):
        frontmatter = company_frontmatter("Example")

        self.assertIn("audience: all", frontmatter)
        self.assertIn("status: community-maintained", frontmatter)
        self.assertIn("source: community-preparation", frontmatter)
        self.assertIn("last_reviewed:", frontmatter)


if __name__ == "__main__":
    unittest.main()
