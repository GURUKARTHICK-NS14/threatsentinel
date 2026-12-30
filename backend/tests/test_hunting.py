import unittest

from app.agents.hunting import build


class HuntingTests(unittest.TestCase):
    def test_signin_evidence_uses_signin_logs(self):
        hunt = build("t", "https://x", ["203.0.113.5"], "Service principal sign-ins")
        self.assertIn("AADServicePrincipalSignInLogs", hunt["sentinel"])

    def test_other_evidence_uses_firewall_logs(self):
        hunt = build("t", "https://x", ["203.0.113.5"], "C2 server")
        self.assertIn("CommonSecurityLog", hunt["sentinel"])

    def test_bad_ip_cannot_enter_query(self):
        with self.assertRaises(ValueError):
            build("t", "https://x", ['1") | take 10 //'], "")


if __name__ == "__main__":
    unittest.main()
