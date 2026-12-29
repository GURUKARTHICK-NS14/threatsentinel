import unittest

from app.agents.iocs import extract


class IocTests(unittest.TestCase):
    def test_defanged(self):
        found = extract("C2 at 203[.]0[.]113[.]5 and hxxps://bad[.]example/a.")
        self.assertEqual(set(found), {("ipv4", "203.0.113.5"),
                                      ("url", "https://bad.example/a")})

    def test_normal_text_ignored(self):
        self.assertEqual(extract("See https://example.com and version 1.2.3.4"), {})

    def test_hash(self):
        self.assertIn(("sha256", "a" * 64), extract("Hash: " + "a" * 64))


if __name__ == "__main__":
    unittest.main()
