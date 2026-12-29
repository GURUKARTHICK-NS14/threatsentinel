import unittest

from app.verification.rules import decide


class DecideTests(unittest.TestCase):
    def check(self, nvd, kev, exists, exploited):
        result = decide(nvd, kev)
        self.assertEqual(result["exists"][0], exists)
        self.assertEqual(result["exploited"][0], exploited)

    def test_nvd_and_kev(self):
        self.check({"id": "x"}, {"cveID": "x"}, "VERIFIED", "VERIFIED")

    def test_nvd_only_is_not_exploited(self):
        self.check({"id": "x"}, None, "VERIFIED", "UNVERIFIED")

    def test_kev_only(self):
        self.check(None, {"cveID": "x"}, "VERIFIED", "VERIFIED")

    def test_missing_is_not_false(self):
        self.check(None, None, "UNVERIFIED", "UNVERIFIED")

    def test_rejected(self):
        self.check({"vulnStatus": "Rejected"}, None, "DISPUTED", "UNVERIFIED")


if __name__ == "__main__":
    unittest.main()
