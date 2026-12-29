import unittest
from datetime import datetime, timezone

from app.verification.gate import evaluate

NOW = datetime(2026, 12, 29, tzinfo=timezone.utc)


def item(status="VERIFIED", checked="2026-12-28T00:00:00+00:00", text="CVE-2026-0001"):
    claim = {"status": status, "checked_at": checked,
             "evidence": ["https://nvd.nist.gov/vuln/detail/CVE-2026-0001"]}
    return {"cve_id": "CVE-2026-0001", "claims": {"exists": claim, "exploited": claim},
            "articles": [{"evidence": text}]}


class GateTests(unittest.TestCase):
    def test_pass_but_no_cisa_means_not_exploited(self):
        result = evaluate(item(), NOW)
        self.assertTrue(result["published"])
        self.assertFalse(result["actively_exploited"])

    def test_held(self):
        for bad in (item(status="UNVERIFIED"), item(checked="2026-12-01T00:00:00+00:00"),
                    item(text="nothing here")):
            self.assertFalse(evaluate(bad, NOW)["published"])


if __name__ == "__main__":
    unittest.main()
