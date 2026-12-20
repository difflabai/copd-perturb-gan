"""Offline regression checks for airway training, exact tests and clinical links."""

import itertools
import json
import sys
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
import scipy.stats as st

# Legacy study loaders add their own directories to sys.path. Keep them from
# shadowing similarly named modules in the rest of this test suite.
with patch.object(sys, "path", list(sys.path)):
    import airway_chart as chart
    import airway_data as a
    import airway_direction as ad
    import airway_response as ar
    import airway_trial as az


class Airway(unittest.TestCase):
    def test_training(self):
        fold = a.read("folds.csv")
        self.assertEqual(len(fold), 36)
        t = a.read("people.csv")
        self.assertEqual(t.n.sum(), 354)
        for i, g in enumerate(a.GROUPS):
            total = int(t[t.stratum == g].n.sum())
            cases = int(t[(t.stratum == g) & t.copd.eq(1)].n.iloc[0])
            y = np.arange(total) < cases
            test = []
            for n, tr, te, z in a.partitions(y):
                self.assertFalse(set(tr) & set(te))
                self.assertTrue(set(z) <= set(tr))
                test.extend(te)
                self.assertTrue(set(y[z]) == {True, False})
            self.assertCountEqual(test, range(total))
            self.assertTrue(
                all(a.SITES[j] != a.SITES[i] for j in ad.sources(a.SITES[i]))
            )
        self.assertEqual(ad.sources(a.FIRST), [4, 5])
        self.assertEqual(ad.sources(smoke="current"), [1, 3, 4])

    def test_saved_directions(self):
        bank = ad.read()
        p = a.read("symbols.csv")
        panel = p.loc[p.primary, "gene"]
        v = ad.decode(bank, ad.EVERYONE, "all", panel)
        old = a.cd.read(a.ROOT / "repurpose/contrasts.csv.gz").set_index("gene")
        target = old.loc[panel, list(a.GROUPS)].to_numpy(float)
        y = (target - target.mean(0)) / target.std(0)
        np.testing.assert_allclose(v, -ad.unit(y.mean(1)), atol=1e-10)
        for size in a.SIZES:
            seeds = [bank[1][f"seed_{s}", size] for s in a.SEEDS]
            np.testing.assert_allclose(
                np.mean(seeds, axis=0), bank[1][ad.PG, size], atol=1e-13
            )
        with self.assertRaises(ValueError):
            ad.decode(bank, ad.PG, "all", ["missing", "missing"])

    def test_sign(self):
        x = np.array([[8, 2, 4], [0, 4, 1], [4, 3, 2], [1, 3, 1.4]])
        y = np.array([1, 0, 1, 0])
        d = ad.contrast(y, x)
        self.assertEqual(ad.metrics(x, y, d)["auc"], 1.0)
        self.assertGreater((x[1] - x[0]) @ ad.unit(d), 0)
        np.testing.assert_allclose(ad.combine([d, 2 * d + 3]), ad.unit(d))

    def test_all_assignments(self):
        rng = np.random.default_rng(643)
        x = np.column_stack((rng.normal(size=(8, 2)), np.zeros(8), np.arange(8) % 2))
        tx = np.array([1, 1, 0, 0, 0, 1, 1, 1], bool)
        for chip in [np.zeros(8), np.arange(8) % 3, np.repeat([0, 1], 4)]:
            ix = [np.flatnonzero(chip == k) for k in np.unique(chip)]
            draw = []
            for candidate in itertools.combinations(range(8), int(tx.sum())):
                status = np.isin(np.arange(8), candidate)
                if any(status[j].sum() != tx[j].sum() for j in ix):
                    continue
                draw.append(
                    sum(
                        len(j)
                        / len(x)
                        * (x[j[status[j]]].mean(0) - x[j[~status[j]]].mean(0))
                        for j in ix
                    )
                )
            hits, n = az.exact(x, tx, chip)
            self.assertEqual(n, len(draw))
            w, leave, boot, _ = az.weights(tx, chip)
            np.testing.assert_array_equal(
                hits, (np.abs(draw) >= abs(w @ x) - 1.0e-11).sum(0)
            )
            np.testing.assert_allclose(boot.mean(0), w, atol=0.018)
            np.testing.assert_array_equal(np.diag(leave), 0)
            self.assertEqual(n, hits[2])

    def test_paired_omissions(self):
        rng = np.random.default_rng(544)
        x = rng.normal(size=24)
        for m in (1, 3, 6):
            u = rng.normal(size=(m, len(x)))
            brute = [
                ad.combine(np.delete(u, j, 1)) @ ad.unit(np.delete(x, j))
                for j in range(len(x))
            ]
            np.testing.assert_allclose(ar.drop_gene(x, u), brute, atol=2.0e-14)
        with self.assertRaises(ValueError):
            az.point(np.array([True, False]), np.array([0, 1]))

    def test_regression(self):
        rng = np.random.default_rng(322)
        cols = ["age", "male", "current", "pack_years", "fev1_pct", "copd"]
        cov = pd.DataFrame(rng.normal(size=(70, 6)), columns=cols)
        cov.loc[5, "pack_years"] = np.nan
        score = rng.normal(size=len(cov))
        y = 5.0 * score + cov.age.to_numpy() + rng.normal(size=len(cov))
        fit = ar.regression(score, cov, y, True)
        X = np.column_stack(
            [np.ones(len(y)), st.zscore(score, ddof=1), cov.fillna(cov.median())]
        )
        inv = np.linalg.pinv(X)
        beta = inv @ y
        E = (y - X @ beta) / (1 - np.diag(X @ inv))
        self.assertEqual(fit["imputed"], 1)
        self.assertAlmostEqual(fit["slope"], beta[1])
        self.assertAlmostEqual(fit["se"], np.sqrt((inv @ np.diag(E**2) @ inv.T)[1, 1]))

    def test_trial_output(self):
        t = a.read("treatment.csv.gz")
        g = a.read("paired.csv.gz")
        self.assertEqual(t.shape[0], 1988)
        self.assertEqual(t.key.nunique(), 12)
        d = json.loads((a.OUT / "decision.json").read_text())
        self.assertEqual(d["trial"]["both"], 19)
        self.assertFalse(d["advance"])
        self.assertEqual(d.pop("trial")["people"], 27)
        self.assertEqual(d, ar.assess(t, g))
        r = t[
            (t.panel == "861")
            & (t.method == ad.PG)
            & (t.smoking == "both")
            & t["size"].eq("all")
        ]
        for key, n in [("Sputum", 2496144), ("Blood", 705432)]:
            b = r[(r.key == key) & (r.subset == "everyone")].iloc[0]
            self.assertEqual(int(float(b.draws)), n)
            self.assertAlmostEqual(float(b.p), float(b.hits) / n)
            self.assertLess(b.low, 0)
            self.assertGreater(b.high, 0)
        self.assertEqual(chart.PATH.read_text(), chart.render())
        ET.fromstring(chart.render())


if __name__ == "__main__":
    unittest.main()
