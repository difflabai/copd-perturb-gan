import unittest

import numpy as np
import pandas as pd

from evaluate import intervals, report, results
from matching import paired_scores
from rank import BASE, SIM, weights


class ResponseTest(unittest.TestCase):
    def test_match_dose_swap(self):
        a = np.eye(14).reshape(7, 2, 14)
        fam = np.array([0, 0, 1, 2, 3, 4, 5])
        t = paired_scores(a, a, fam).query("rule=='matched'")
        self.assertTrue(
            t.win.eq(1).all() and t.own_rank.eq(1).all() and t.dose_credit.eq(1).all()
        )
        self.assertTrue(t[t.idx == 0].outside.eq(5).all())
        inv = paired_scores(a, a[:, ::-1, :], fam).query("rule=='matched'")
        self.assertTrue(inv.dose_credit.eq(0).all())
        ties = paired_scores(a, np.repeat(a[:, [0], :], 2, axis=1), fam)
        self.assertTrue(ties.dose_credit.eq(0.5).all())

    def test_same_substitution(self):
        m = np.eye(5) * 0.7 + 0.3
        x = weights(m, m, np.zeros((5, 5)), np.arange(3), np.array([3, 4]), m, m)
        self.assertEqual(len(x), len(BASE) + len(SIM) + 2)
        for i in [-1, -2, -3, -4, -5]:
            np.testing.assert_allclose(x[i], x[BASE.index("mix")])

    def test_incomplete(self):
        t = pd.DataFrame(
            {
                "n_pass": [2, 1, 0, 1],
                "available": [2, 2, 1, 3],
                "label": [1.0, 0.0, 0.0, 0.0],
            }
        )
        np.testing.assert_equal(
            results("alz", t).slot.to_numpy(), np.array([1.0, np.nan, np.nan, 0.0])
        )

    def test_dose_and_uncertain(self):
        t = pd.DataFrame(
            {
                "seen_z05": [2.0, 2.0],
                "seen_z5": [-2.0, -2.0],
                "label": [1.0, 1.0],
                "um": [5.0, 0.5],
            }
        )
        self.assertEqual(results("copd", t).slot.tolist(), [0.0, 1.0])
        b = pd.DataFrame(
            {
                "seen_alp": [0.6, 0.75, np.nan],
                "alp_low": [0.55, 0.69, np.nan],
                "alp_high": [0.69, 0.87, np.nan],
                "label": [1.0, 0.0, np.nan],
            }
        )
        np.testing.assert_equal(
            results("osteo", b).slot.to_numpy(), np.array([1.0, np.nan, np.nan])
        )

    def test_paired(self):
        q = pd.DataFrame(
            {
                "key": list("abcdefgh"),
                "label": [1.0, 0.0, 1.0, 0.0, 0.0, 0.0, np.nan, 0.0],
                "family": list("ababcdde"),
            }
        )
        q["score"] = np.arange(8)[::-1]
        q["target"] = q.label
        q["rank"] = np.arange(8) + 1
        q["selected"] = q["rank"] <= 5
        q["n_fit"] = 6
        q["slot"] = q.label
        q["suppressed"] = False
        z = pd.concat(
            [q.assign(rule=k) for k in ["mix", "structure"]], ignore_index=True
        )
        a = intervals(z, 1000)
        self.assertTrue(a.lower.eq(0).all() and a.upper.eq(0).all())
        self.assertTrue(report(z).hits.eq(2).all())
        self.assertTrue(a.no_positive.gt(0).all())


if __name__ == "__main__":
    unittest.main()
