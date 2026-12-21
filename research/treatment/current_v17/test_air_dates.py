"""Prevent updated older trials from becoming apparently new trials."""

import unittest

import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import air_dates as dates


class Dates(unittest.TestCase):
    def setUp(self):
        self.t = pd.DataFrame(
            {
                "enrolled": [401, 400, 1000],
                "submitted": ["2020-01-01"] * 2 + ["2024-01-25"],
                "posted": ["2024-01-25", "2020-12-01", "2024-01-26"],
                "updated": ["2026-01-01"] * 3,
            }
        )

    def test_thresholds_and_updates(self):
        x = dates.timing(self.t)
        self.assertEqual(x.outside.tolist(), [False, True, True])
        self.assertEqual(x.later_posting.tolist(), [False, False, True])
        self.assertFalse(x.later_submission.any())

    def test_temporal(self):
        self.t.loc[1, "posted"] = "2019-01-01"
        with self.assertRaises(ValueError):
            dates.timing(self.t)


if __name__ == "__main__":
    unittest.main()
