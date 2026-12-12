"""Check patient contrasts and uncertainty with synthetic subjects only."""

import itertools
import unittest

import numpy as np
import pandas as pd

from axes import CHEM, CONTROLS, DISEASE, GADD, MODEL, OBSERVED, RADD, assemble, unit
from participant import (
    agreement,
    credits,
    decisions,
    envelope,
    localized,
    loo,
    relative,
    resample,
    strict,
    summary,
)
from visits import DOSES, PL, POST, PRE, samples


def testrun(n=20):
    rng = np.random.default_rng(141)
    genes = CONTROLS + ["a", "b", "c", "d", "e"]
    z = pd.DataFrame(
        rng.normal(size=(len(genes), 4)),
        index=genes,
        columns=[RADD, GADD, DISEASE, "partial"],
    )
    z.at["e", "partial"] = np.nan
    m = pd.DataFrame(
        rng.normal(size=(len(genes) - 1, 4)),
        index=genes[:-1],
        columns=[MODEL, OBSERVED, CHEM, "constant"],
    )
    m["constant"] = 0
    w, mask, detail, common = assemble(z, m)
    d = pd.DataFrame(rng.normal(size=(n, len(genes))), columns=w.index)
    return d, w, mask, detail, common


class Checks(unittest.TestCase):
    def test_paired(self):
        a = pd.DataFrame(
            [
                ["p", k, "Sputum", v]
                for k, v in itertools.product([DOSES[0], PL], [PRE, POST])
            ],
            columns=["person", "treatment", "tissue", "period"],
            index=["i", "j", "k", "l"],
        )
        p = samples(a, "Sputum", DOSES[0])
        x = pd.DataFrame([1.0, 3.0, 5.0, 12.0], index=a.index)
        self.assertEqual(strict(x, p).iloc[0, 0], -5)
        self.assertEqual(envelope(x, p).min_mean.item(), -5)
        self.assertEqual(envelope(x, p).max_mean.item(), -5)
        p.at["p", "b"] = "j"
        with self.assertRaises(ValueError):
            strict(x, p)

    def test_possible_baselines(self):
        p = pd.DataFrame(
            [
                {
                    "a": "a",
                    "b": "b",
                    "ua": ("x", "y"),
                    "ub": ("y",),
                    "strict": False,
                    "any_pre": True,
                }
            ]
        )
        x = pd.DataFrame(
            [[4.0, 2.0], [3.0, 1.0], [2.0, 1.0], [0.0, 4.0]], index=["a", "b", "x", "y"]
        )
        z = envelope(x, p)
        np.testing.assert_allclose(z.min_mean, [-1, 1])
        np.testing.assert_allclose(z.max_mean, [1, 4])
        np.testing.assert_allclose(z.min_match, [0, 1])
        np.testing.assert_allclose(z.max_match, [1, 1])
        with self.assertRaises(ValueError):
            credits([np.nan])

    def test_support(self):
        d, w, mask, _detail, genes = testrun()
        self.assertEqual(len(genes), 7)
        self.assertEqual(mask["wide " + GADD].sum(), 8)
        self.assertEqual(w.at["e", MODEL], 0)
        np.testing.assert_allclose(unit(pd.Series([10.0, 10.0])), 0)
        vals, _, _ = agreement(d, w, mask)
        np.testing.assert_allclose(vals["published markers"], -d[CONTROLS].mean(axis=1))
        with self.assertRaises(ValueError):
            agreement(d, w.iloc[::-1], mask)

    def test_effect(self):
        d, w, mask, _detail, _genes = testrun()
        x = d * 0.1 + 10 * w[MODEL]
        b = resample(len(x))
        self.assertEqual(b.shape, (5000, len(d)))
        np.testing.assert_allclose(b.sum(axis=1), 1)
        report, c = summary(x, w, mask, b)
        q = report.set_index("rule")
        self.assertEqual(q.at[MODEL, "positive"], len(d))
        self.assertTrue(q.at[MODEL, "group_cosine"] > 0.9)
        self.assertEqual(q.at["constant", "match"], 0.5)
        self.assertTrue(pd.isna(q.at["constant", "sign_p"]))
        r = relative(c, b)
        z = localized(c, 1 - c.iloc[::-1])
        self.assertEqual(z.loc[z.rule == MODEL, "delta"].item(), 1.0)
        scores, gains, both = [
            pd.concat([tab.assign(tissue="Sputum", dose=a) for a in DOSES])
            for tab in [report, r, z]
        ]
        self.assertTrue(
            decisions(scores, gains, both).set_index("rule").at[MODEL, "activity"]
        )

    def test_loo(self):
        d = pd.DataFrame(np.eye(10))
        self.assertEqual(loo(d).match.tolist(), [0, 0, 0])
        self.assertEqual(loo(d).train.tolist(), [3, 5, 9])
        with self.assertRaises(ValueError):
            loo(pd.concat([d, d]))


if __name__ == "__main__":
    unittest.main()
