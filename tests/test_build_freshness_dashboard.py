import tempfile
import unittest
from datetime import date
from pathlib import Path

from scripts.build_freshness_dashboard import build_dashboard, parse_metadata, render_dashboard


class FreshnessDashboardTests(unittest.TestCase):
    def test_parses_metadata(self):
        text = "---\nstatus: verified\nsource: official\nowner: mobile-team\nlast_reviewed: 2026-01-01\n---\n# Guide\n"

        fields = parse_metadata(text)

        self.assertEqual(fields["owner"], "mobile-team")
        self.assertEqual(fields["status"], "verified")

    def test_reports_stale_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "guide.md").write_text(
                "---\nstatus: reviewed\nsource: general\nowner: unassigned\nlast_reviewed: 2025-01-01\n---\n# Guide\n",
                encoding="utf-8",
            )

            rows, missing, stale, counts = build_dashboard(root, date(2026, 12, 4))
            dashboard = render_dashboard(rows, missing, stale, counts, date(2026, 12, 4))

            self.assertIn("guide.md", stale)
            self.assertIn("Review due", dashboard)


if __name__ == "__main__":
    unittest.main()
