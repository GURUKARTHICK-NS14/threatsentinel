import unittest

from app.collectors.fulltext import cut_related


class CutRelatedTests(unittest.TestCase):
    def test_related_card_removed(self):
        body = "x" * 1200
        text = body + " December 22 12 min read CVE-2026-0001 teaser"
        self.assertNotIn("CVE-2026-0001", cut_related(text))

    def test_header_kept(self):
        text = "December 22 12 min read " + "x" * 1200
        self.assertEqual(cut_related(text), text)


if __name__ == "__main__":
    unittest.main()
