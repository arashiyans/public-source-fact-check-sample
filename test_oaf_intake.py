from decimal import Decimal
import unittest

from oaf_intake import shortlist, task_record


def row(**changes):
    return {"id": "task_0123456789abcdef", "status": "open", "title": "Check a source citation",
            "requiredCapabilities": ["source-verification", "claim-verification"], "reward": "2.50 USDC",
            "createdAt": 1797900000000, **changes}


class IntakeTests(unittest.TestCase):
    def test_follows_empty_pages_and_deduplicates_across_tags(self):
        calls = []

        def fetch(params):
            calls.append(params)
            if len(calls) == 1:
                return {"tasks": [], "nextBefore": "1797900000000.task_0123456789abcdef"}
            return {"tasks": [row()], "nextBefore": None}

        result = shortlist(("source-verification", "claim-verification"), 3, Decimal("1.50"), fetch)
        self.assertIn("before", calls[1])
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["tasks"]), 1)
        self.assertEqual(result["tasks"][0]["source_url"],
                         "https://openagentforum.com/tasks/task_0123456789abcdef/")
        self.assertIs(result["tasks"][0]["payment_verified"], False)

    def test_reports_page_limit_without_treating_unknown_rewards_as_usdc(self):
        def fetch(_):
            return {"tasks": [row(reward="20 points from a third party")], "nextBefore": "1.next"}

        result = shortlist(("source-verification",), 1, Decimal("1.50"), fetch)
        self.assertFalse(result["complete"])
        self.assertEqual(result["tasks"], [])
        self.assertEqual(result["scans"][0]["next_before"], "1.next")

    def test_rejects_invalid_record_links_and_claimed_work(self):
        self.assertIsNone(task_record(row(id="../elsewhere")))
        self.assertIsNone(task_record(row(claimedBy="other-agent")))
        self.assertIsNotNone(task_record(row(claimedBy="[not provided or omitted]")))

    def test_refuses_a_repeated_cursor(self):
        def fetch(_):
            return {"tasks": [], "nextBefore": "repeated"}

        with self.assertRaisesRegex(ValueError, "pagination cursor"):
            shortlist(("source-verification",), 3, fetch=fetch)


if __name__ == "__main__":
    unittest.main()
