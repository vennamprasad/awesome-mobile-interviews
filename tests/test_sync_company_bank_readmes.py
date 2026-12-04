import tempfile
import unittest
from pathlib import Path

from scripts.sync_company_bank_readmes import (
    END_MARKER,
    START_MARKER,
    build_table,
    sync,
)


class CompanyDirectorySyncTests(unittest.TestCase):
    def test_builds_links_for_all_direct_guides(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            category = root / "Example"
            for name in ("Alpha", "Beta"):
                folder = category / name
                folder.mkdir(parents=True)
                (folder / f"{name}.md").write_text("# Guide\n")

            table = build_table([
                (name, name, f"{name}.md")
                for name in ("Alpha", "Beta")
            ])

            self.assertIn("[Alpha.md](./Alpha/Alpha.md)", table)
            self.assertIn("[Beta.md](./Beta/Beta.md)", table)

    def test_validates_and_updates_marked_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            category = root / "interviews" / "company-banks" / "product-based"
            category.mkdir(parents=True)
            folder = category / "Example"
            folder.mkdir()
            (folder / "Example.md").write_text("# Example\n")
            readme = category / "README.md"
            readme.write_text(
                f"# Directory\n{START_MARKER}\nold\n{END_MARKER}\n",
                encoding="utf-8",
            )
            service = root / "interviews" / "company-banks" / "service-based"
            service.mkdir(parents=True)
            (service / "README.md").write_text(
                f"# Directory\n{START_MARKER}\nold\n{END_MARKER}\n",
                encoding="utf-8",
            )

            self.assertEqual(sync(root, False), [
                "interviews/company-banks/product-based/README.md: company directory is stale",
                "interviews/company-banks/service-based/README.md: company directory is stale",
            ])
            self.assertEqual(sync(root, True), [])
            self.assertIn("[Example.md](./Example/Example.md)", readme.read_text())


if __name__ == "__main__":
    unittest.main()
