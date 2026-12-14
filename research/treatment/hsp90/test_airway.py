"""Small independent checks of panel construction and donor inference."""

import unittest

import numpy as np
import pandas as pd

# isort: off
from paired_stats import (
    SIGNS,
    benchmark,
    ref_stats,
    remove,
    summary,
    unit,
    oppose_stats,
    opposition,
)
from tissue import d, arm, templates, transfer, verdict, ACTIVE
from airway_input import permitted
# isort: on


class Paired(unittest.TestCase):
    def test_who_can_enter(self):
        self.assertTrue(permitted(2, "IL13", False))
        for b, t in [(2, "IL13+Geldanamycin"), (1, "ISOX"), (1, "Vehicle")]:
            self.assertFalse(permitted(b, t, False))
            self.assertTrue(permitted(b, t, True))

    def test_pairs(self):
        index = pd.MultiIndex.from_product(
            [[1], ["A"], list(range(8, 0, -1))], names=["batch", "arm", "donor"]
        )
        z = pd.DataFrame(np.arange(8), index=index)
        self.assertEqual(arm(z, 1, "A").iloc[0, 0], 7)
        with self.assertRaises(ValueError):
            arm(z.iloc[:-1], 1, "A")

    def test_max_t(self):
        x = np.random.default_rng(9).normal(size=(8, 11))
        raw, adj = ref_stats(x)
        y = SIGNS[:, :, None] * x
        tt = np.abs(y.mean(1)) / y.std(1, ddof=1)
        np.testing.assert_array_equal((tt >= tt[-1]).mean(0), raw)
        np.testing.assert_array_equal((tt.max(1)[:, None] >= tt[-1]).mean(0), adj)
        self.assertTrue(np.all(adj >= raw))

    def test_constant_ties(self):
        table = summary(pd.DataFrame({"zero": np.zeros(8), "one": np.ones(8)}))
        self.assertEqual(table.at["one", "exact"], 2 / 256)
        self.assertEqual(table.at["zero", "maxT"], 1)
        self.assertEqual(benchmark([1, 1, 1], 1, None)["percentile"], 50)
        self.assertEqual(
            benchmark([1, 1, 2], 1, ["unknown", "clear", "warning"])[
                "warning_among_higher"
            ],
            1,
        )

    def test_growth(self):
        a = np.arange(6)
        b = remove(np.array([9, 3, 1, 3, 1, 4]), a)
        self.assertAlmostEqual(b @ a, 0)
        self.assertAlmostEqual(b @ b, 1)
        with self.assertRaises(ValueError):
            remove(a, a)
        with self.assertRaises(ValueError):
            unit(np.ones(3))

    def test_no_control_reuse(self):
        x = np.random.default_rng(5).normal(size=(8, 100))
        a = opposition(-x, x)
        y = x.copy()
        y[0] *= 20
        self.assertAlmostEqual(a[0], opposition(-x, y)[0])
        self.assertNotAlmostEqual(a[1], opposition(-x, y)[1])
        # Four copies of the held person must all be absent from its comparison.
        self.assertAlmostEqual(
            opposition(-x, y, [0, 0, 0, 0, 1, 2])[1], opposition(-x, x, [0, 1, 2])[0]
        )
        tab = oppose_stats(-x, x)
        self.assertGreater(tab.iloc[1]["mean"], tab.iloc[0]["mean"])

    def test_synthetic_panel(self):
        rng = np.random.default_rng(55)
        genes = pd.Index(list("abcdefghijklmno"))
        a, b = d.PAIR
        keys = [a, b] + [str(j) for j in range(254)] + sorted(d.TARGETS - {a, b})
        z = pd.DataFrame(
            {
                "prior_test": [True] * 256 + [False] * 5,
                "growth": ["warning"] * 11 + ["clear"] * 250,
                "name": keys,
            },
            index=keys,
        )
        z.loc[[d.GEL, a, b], "name"] = ["geldanamycin", "luminespib", "biib021"]
        u = {
            l: pd.DataFrame(
                rng.normal(size=(261, len(genes))), index=z.index, columns=genes
            )
            for l in ["target", "lower"]
        }
        r = {k: rng.normal(size=u["target"].shape) for k in d.FULL}
        r[d.MEAN][:] = r[d.MEAN][0]
        dirs, controls = templates(z, u, r, genes)
        self.assertEqual(len(dirs), 48)
        unit_val = rng.normal(size=(8, len(genes)))
        tables = transfer(unit_val, dirs, controls, z, "cosine")
        s, up, g, _ = [x.assign(state=ACTIVE, scale="cosine") for x in tables]
        self.assertEqual(up[up.source == d.MEAN].iloc[0].percentile, 50)
        self.assertEqual(up[up.background == "matched warning pairs"].n.max(), 36)
        self.assertEqual(set(verdict(s, up, g)), {"linked_pass", "pair_pass"})
