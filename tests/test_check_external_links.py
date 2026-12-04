import unittest

from scripts.check_external_links import external_urls


class ExternalLinkTests(unittest.TestCase):
    def test_extracts_unique_http_urls(self):
        markdown = (
            "[Docs](https://example.com/docs)\n"
            "[Repeated](https://example.com/docs)\n"
            "[Local](../guide.md)\n"
        )

        urls = external_urls(markdown)

        self.assertEqual(urls, ["https://example.com/docs"])


if __name__ == "__main__":
    unittest.main()
