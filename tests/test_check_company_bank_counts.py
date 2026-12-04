import tempfile
import unittest
from pathlib import Path

from scripts.check_company_bank_counts import (
    END_MARKER,
    START_MARKER,
    inventory_counts,
    update_count_blocks,
    validate,
)


class CompanyBankCountTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        for category in ("product-based", "service-based"):
            (self.root / "interviews" / "company-banks" / category).mkdir(parents=True)
        self._add_bank("product-based", "Acme")
        self._add_bank("product-based", "Example")
        self._add_bank("service-based", "Consulting")
        for path in (
            "README.md",
            "interviews/README.md",
            "ROADMAP.md",
            "interviews/company-banks/product-based/README.md",
            "interviews/company-banks/service-based/README.md",
        ):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                f"# Index\n{START_MARKER}\nplaceholder\n{END_MARKER}\n",
                encoding="utf-8",
            )

    def tearDown(self):
        self.temporary_directory.cleanup()

    def _add_bank(self, category, name):
        folder = self.root / "interviews" / "company-banks" / category / name
        folder.mkdir()
        (folder / f"{name}.md").write_text(f"# {name}\n", encoding="utf-8")

    def test_counts_only_direct_folders_with_markdown_guides(self):
        nested = self.root / "interviews" / "company-banks" / "product-based" / "Acme" / "nested"
        nested.mkdir()
        (nested / "extra.md").write_text("# Extra\n", encoding="utf-8")
        (self.root / "interviews" / "company-banks" / "service-based" / "empty").mkdir()

        self.assertEqual(inventory_counts(self.root), {"product": 2, "service": 1})

    def test_updates_and_validates_generated_count_blocks(self):
        counts, issues = update_count_blocks(self.root)

        self.assertEqual(counts, {"product": 2, "service": 1})
        self.assertEqual(issues, [])
        self.assertEqual(validate(self.root), (counts, []))

    def test_detects_inventory_changes_until_summaries_are_refreshed(self):
        update_count_blocks(self.root)
        self._add_bank("service-based", "NewConsultancy")

        counts, issues = validate(self.root)

        self.assertEqual(counts, {"product": 2, "service": 2})
        self.assertEqual(len(issues), 4)
        self.assertTrue(all("stale" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()