"""Exercise the matching, held-out scoring, weighting and decision rules."""

import unittest

import numpy as np
import pandas as pd

import head_check as hc
from head_inputs import MOST, PRIMARY, eligible, joins
from head_rank import METHODS, collapse, difference, inputs


def rows():
    pair1 = {
        "a": "a",
        "b": "b",
        "low": 0.1,
        "high": 1.0,
        "lines": "X|Y|Z",
        "earlier": False,
    }
    pair2 = {
        "a": "a",
        "b": "c",
        "low": 0.1,
        "high": 1.0,
        "lines": "V|X|Z",
        "earlier": True,
    }
    return pd.DataFrame([pair1, pair2])


class MatchTests(unittest.TestCase):
    def test_honor_both_limits_and_three_lines(self):
        ample = set("ABCD")
        options = {0.1: ample, 0.15: ample, 0.2: ample, 0.3: set("ABXY"), 11.0: ample}
        self.assertEqual(set(eligible(options, 100)), {(0.1, 0.2)})
        self.assertEqual(eligible(options, 0.19), {})

    def test_choose_and_do_not_pool(self):
        early = {"d": (0.1, 0.2), "e": (0.1, 0.3), "f": (0.1, 0.2)}
        fam = {"d": "a", "e": "b", "f": "a"}
        data = {
            (0.1, 0.2): {j: set("ABCD") for j in early},
            (0.1, 0.3): {j: set("ABD") for j in early},
            (0.15, 0.3): {j: set("ACD") for j in early},
        }
        z = joins(data, fam, early)
        self.assertEqual(len(z), 4)
        self.assertFalse(z.earlier.any())
        self.assertTrue(z[z.rule.eq(PRIMARY)].low.eq(0.15).all())
        self.assertTrue(z[z.rule.eq(MOST)].lines.eq("A|B|C|D").all())
        data[(0.15, 0.3)]["d"] = set("BDE")
        z = joins(data, fam, early)
        self.assertEqual(z[z.a.eq("d") & z.rule.eq(PRIMARY)].low.item(), 0.1)

    def test_two_endpoints_use_weaker_score(self):
        x = rows()
        a = inputs(x)
        self.assertEqual(len(a), 4)
        r = []
        for v in a.itertuples():
            for k in ("low", "high"):
                val = 4 if k == "high" else {"a": 3, "b": 2, "c": 1}[v.key]
                r.append(
                    dict(
                        key=v.key,
                        pert_dose=getattr(v, k),
                        lines=v.lines,
                        **dict.fromkeys(METHODS, val),
                    )
                )
        result = collapse(a, pd.DataFrame(r))
        p = difference(x, result)
        self.assertEqual(p.Mean.tolist(), [1, 2])
        with self.assertRaises(ValueError):
            difference(x, result.iloc[:-1])

    def test_credited_ties_and_shared_plates(self):
        x = rows().assign(**{k: [0.0, 1.0] for k in METHODS})
        data = pd.DataFrame(
            [
                {
                    "key": k,
                    "name": k,
                    "family": k,
                    "low": 0.1,
                    "high": 1.0,
                    "initial": i,
                    "remaining": r,
                    "minimum": min(i, r),
                    "pass_direct": min(i, r) > 0,
                    "pass_generated": False,
                    "under_peak": True,
                    "warning": False,
                }
                for k, i, r in [("a", 0.9, 0.8), ("b", 0.4, -0.6), ("c", 0.8, 0.9)]
            ]
        )
        plates = {
            (k, u): {k, "x" if k != "c" else "z"} for k in "abc" for u in (0.1, 1.0)
        }
        z = hc.pairs(x, data, plates)
        self.assertEqual(z.stable.tolist(), [True, False])
        self.assertEqual(z.shared.tolist(), [True, False])
        self.assertEqual(z.sole_hit.tolist(), [True, False])
        self.assertEqual(z.Mean.iloc[0], 0.5)
        self.assertTrue(np.isnan(z.Mean.iloc[1]))
        self.assertTrue(z.both_clear.all())

    def test_family_draws(self):
        x = pd.DataFrame(
            dict(
                family_a=list("ABA"),
                family_b=list("BAC"),
                **{m: [1.0, 1.0, 0.0] for m in METHODS},
            )
        )
        index = pd.Index(["A", "B", "C"])
        draw = np.array([[1, 2, 0], [1, 0, 2], [0, 2, 1], [1, 1, 2]])
        drug, fam = hc.evaluate(x, index, draw)
        self.assertEqual(drug[1], 2)
        np.testing.assert_allclose(drug[2][:, 0], [2 / 3, 1, 0, np.nan, 0.5])
        np.testing.assert_allclose(fam[2][:, 0], [0.5, 1, 0, np.nan, 1 / 3])
        self.assertTrue(np.isnan(hc.evaluate(x.iloc[:0], index, draw)[0][2]).all())
        x.loc[0, "family_b"] = "A"
        with self.assertRaises(ValueError):
            hc.evaluate(x, index, draw)
        ids, counts = hc.sample("ACABC", n=15)
        self.assertTrue(index.equals(ids))
        self.assertTrue((counts.sum(axis=1) == 3).all())

    def test_five_points_and_uncertainty(self):
        x = np.full((21, len(METHODS)), 0.49)
        x[:, METHODS.index(hc.SEEDS[0])] = 0.56
        x[:, METHODS.index(hc.SEEDS[1])] = 0.53
        x[1:, METHODS.index("Mean")] = 0.57
        z = pd.DataFrame(hc.contrasts(x, {})).set_index(["method", "reference"])
        for seed in hc.SEEDS:
            self.assertTrue(z.at[(seed, "chance"), "passes"])
            self.assertFalse(z.at[(seed, "Mean"), "passes"])
        self.assertFalse(z.at[(hc.SEEDS[1], "Median"), "passes"])
        self.assertTrue(z.at[(hc.SEEDS[0], "Median"), "passes"])


if __name__ == "__main__":
    unittest.main()
