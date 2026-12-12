"""Independent known answers for screening metrics and family bootstrap."""

import unittest

import numpy as np
import pandas as pd

from assess import adjudicate, average_precision, conditional_intervals, rank_metrics


class ScoreTests(unittest.TestCase):
    def test_average_precision_and_no_hits(self):
        y = np.array([1, 0, 1, 0])
        w = np.array([[1, 1, 1, 1], [0, 3, 2, 1], [0, 2, 0, 1]])
        np.testing.assert_allclose(
            average_precision(y, w), [(1 + 2 / 3) / 2, 0.4, np.nan]
        )
        np.testing.assert_allclose(
            average_precision(y, w, [False, True, False, True]), [0.5, 1 / 3, np.nan]
        )

    def test_selected_concentration(self):
        x = pd.DataFrame(
            {
                "label": [1.0, 1.0],
                "um": [0.5, 5.0],
                "seen_z05": [-2, 1.96],
                "seen_z5": [3, 2.1],
            }
        )
        t = adjudicate("copd", x)
        self.assertEqual(t.slot.tolist(), [0.0, 1.0])
        self.assertEqual(t.suppressed.tolist(), [True, False])

    def test_do_not_refill_ambiguous_slots(self):
        x = pd.DataFrame(
            {
                "label": [np.nan] * 6,
                "seen_alp": [0.69, np.nan, 0.6, 1.0, 1.0, 0.5],
                "score": -np.arange(6),
                "rank": np.arange(1, 7),
                "key": list("abcdef"),
                "family": list("aabcde"),
                "rule": "combined",
                "n_fit": 10,
                "target": -0.5,
                "selected": [True] * 5 + [False],
            }
        )
        x["alp_low"] = x.seen_alp - 0.02
        x["alp_high"] = x.seen_alp + 0.02
        result = rank_metrics(adjudicate("osteo", x))
        self.assertEqual(
            (result["pool"], result["readable"], result["positives"]), (6, 5, 3)
        )
        self.assertEqual((result["hits"], result["unknown"]), (1, 2))

    def test_zero_positive_rate_for_one_positive_family(self):
        x = pd.DataFrame(
            {
                "label": [1, 1, 0, 0],
                "key": list("abcd"),
                "family": list("aabb"),
                "rule": "combined",
                "rank": [1, 2, 3, 4],
            }
        )
        y = x.assign(rule="other", rank=[4, 3, 2, 1])
        test = conditional_intervals(pd.concat([x, y]))
        self.assertLess(abs(test.no_positive.min() - 0.25), 0.02)
        self.assertEqual(test.gain_high[0], 0)
        self.assertGreater(test.gain_high[1], 0)
        self.assertEqual(test.gain_low[1], 0)


if __name__ == "__main__":
    unittest.main()
