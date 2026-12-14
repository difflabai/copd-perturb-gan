"""Checks of the follow-up outcome joins on constructed examples."""

import unittest

import pandas as pd

from adjudicate_feedback import EARLY, compare, rules, score
from choose import ELITE, FRESH, NORMAL, PRIMARY_NAME, tag


def constructed():
    t = pd.DataFrame(
        {
            "group": list("AABBCDEF"),
            "outcome": [
                "pass",
                "pass",
                "fail",
                "unknown",
                "fail",
                "fail",
                "pass",
                "fail",
            ],
            "reward": [1, 1, 0, 0, -1, 0, 1, 0],
            "warning": [False, False, False, False, True, False, False, False],
        }
    )
    return t.set_index(pd.Index(list("abcdefgh"), name="id"))


class Score(unittest.TestCase):
    def test_family_credit(self):
        a = constructed()
        v = compare(a.loc[list("abcde")], a.loc[list("cfgeh")])
        self.assertEqual(v["lower_delta"], 1)
        self.assertEqual(v["upper_delta"], 2)
        self.assertEqual(v["min_after_one"], -1)
        self.assertEqual(v["max_after_one"], 2)
        self.assertEqual(v["shared"], 2)

    def test_unknown(self):
        a = constructed()
        result, picks, pairs = score(a, {EARLY: list("abcde"), "Other": list("cdefg")})
        self.assertEqual(list(result.hits), [2, 1])
        self.assertEqual(list(result.upper), [3, 2])
        self.assertEqual(list(result.warning), [1, 1])
        self.assertEqual(list(result.families), [1, 1])
        self.assertEqual(len(picks), 10)
        self.assertEqual(len(pairs), 1)
        self.assertAlmostEqual(result.random_expected.iloc[0], 5 * 3 / 8)

    def test_reject_invalid(self):
        for ids in ["aaaab", "abcd", "abcdi"]:
            with self.assertRaisesRegex(ValueError, "Invalid list"):
                score(constructed(), {EARLY: list(ids)})

    def test_two_seeds_and_warning(self):
        m = (
            [EARLY]
            + [tag(k, 251) for k in [ELITE, FRESH, NORMAL, PRIMARY_NAME]]
            + [PRIMARY_NAME]
        )
        t = pd.DataFrame(
            {
                "method": m,
                "hits": [0, 1, 0, 1, 2, 3],
                "families": [0, 1, 0, 1, 2, 3],
                "warning": 0,
            }
        )
        t["upper"] = t.hits
        self.assertTrue(rules(t)["qualify"])
        self.assertFalse(rules(t)["credit_generated_states"])
        t.loc[t.method.eq(PRIMARY_NAME), "warning"] = 1
        self.assertFalse(rules(t)["qualify"])
        self.assertFalse(rules(t.iloc[:-1])["primary_available"])


if __name__ == "__main__":
    unittest.main()
