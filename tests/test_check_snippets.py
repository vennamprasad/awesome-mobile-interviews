import unittest
from pathlib import Path

import importlib.util
import shutil


MODULE_PATH = Path(__file__).with_name("snippets") / "check_snippets.py"
SPEC = importlib.util.spec_from_file_location("check_snippets", MODULE_PATH)
CHECK_SNIPPETS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK_SNIPPETS)


class SnippetHarnessTests(unittest.TestCase):
    def test_maps_languages_to_platforms(self):
        self.assertEqual(CHECK_SNIPPETS.runtime_for("unknown"), None)

    def test_check_one_skips_missing_runtime(self):
        status, detail = CHECK_SNIPPETS.check_one(Path("test.md"), "swift", "let value = 1")

        if shutil_which("swiftc"):
            self.assertIn(status, {"passed", "failed"})
        else:
            self.assertEqual(status, "skipped")


def shutil_which(name):
    import shutil
    return shutil.which(name)


if __name__ == "__main__":
    unittest.main()
