"""Small counterexamples for the study record checks."""

import unittest

from field_check import RILA, discordant, meaning, pattern


def record(a, b):
    return {
        "groups": [
            {"id": "x", "title": "drug", "description": a},
            {"id": "y", "title": "placebo", "description": b},
        ]
    }


class TestCheck(unittest.TestCase):
    def test_reciprocal(self):
        x = record("Active", "Oral Placebo")
        y = record("oral   placebo", "ACTIVE")
        self.assertEqual(pattern([x, x, y]), [3])
        self.assertEqual(set(discordant(y["groups"])), {"x", "y"})

    def test_uncertain(self):
        a = record("Drug", "Placebo")
        b = record("Placebo", "Drug")
        self.assertEqual(pattern([a, b]), [])
        self.assertEqual(pattern([record("oral", "oral")] * 4), [])
        self.assertEqual(pattern([{}, a, a, record("Drug", "Drug")]), [])

    def test_one_sided(self):
        for body in [{"ciNumSides": "ONE_SIDED"}, {"pValueComment": "1-sided test"}]:
            self.assertEqual(
                meaning("sample", 2, 1, {**body, "pValue": ".02"}), "one_sided"
            )

    def test_probability(self):
        self.assertEqual(
            meaning(
                "sample",
                3,
                2,
                {"pValue": ".03", "groupDescription": "Bayesian posterior"},
            ),
            "probability_language",
        )
        self.assertEqual(
            meaning(RILA, 5, 1, {"pValue": "0.828"}), "posterior_from_paper"
        )
        self.assertEqual(meaning(RILA, 4, 1, {"pValue": "0.026"}), "unflagged")
        with self.assertRaises(ValueError):
            meaning(RILA, 5, 1, {"pValue": "0.028"})


if __name__ == "__main__":
    unittest.main()
