import unittest

from app.collectors.fulltext import article_text


class SplitTagTests(unittest.TestCase):
    def test_inline_tag_does_not_split_word(self):
        page = "<article><p>bad[.]ne<span>t</span></p><p>next</p></article>"
        self.assertEqual(article_text(page), "bad[.]net next")


if __name__ == "__main__":
    unittest.main()
