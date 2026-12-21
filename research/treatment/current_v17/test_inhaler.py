"""Check paired person estimates, perturbation identity and loss of any single gene."""

import json
import unittest

import numpy as np
import pandas as pd
from scipy.stats import t

from iteration_scope import local_imports

with local_imports():
    import inhaler_robustness as other
    from inhaler_robustness import a, c, p, u


class ContrastTests(unittest.TestCase):
    def setUp(self):
        self.status = np.repeat([False, True], [9, 8])
        self.treat = np.r_[np.arange(9) < 4, np.arange(8) < 3]
        self.design = c.pattern(self.status, self.treat)
        self.rng = np.random.default_rng(71)
        self.z = self.rng.integers(-2, 4, (17, 5))

    def test_matches_against_person_loops(self):
        parts = c.compare(self.z, self.design)

        def fraction(i, j):
            return np.mean(
                [np.sign(self.z[h] - self.z[k]) * 0.5 + 0.5 for h in i for k in j],
                axis=0,
            )

        for key, (one, zero, w1, w0) in self.design.items():
            record = parts[key]
            np.testing.assert_allclose(record["fraction"], fraction(one, zero))
            for row in range(len(self.z)):
                np.testing.assert_allclose(
                    record["omit"][row], fraction(one[one != row], zero[zero != row])
                )
            for k in [0, 15, c.N - 1]:
                i, j = [
                    np.repeat(rows, np.rint(weights[k] * len(rows)).astype(int))
                    for rows, weights in [(one, w1), (zero, w0)]
                ]
                np.testing.assert_allclose(
                    record["draws"][k], fraction(i, j), atol=1e-12
                )
        for k in parts["current"]:
            x, y = parts["former"][k], parts["current"][k]
            np.testing.assert_allclose(parts["difference"][k], x - y)
            np.testing.assert_allclose(parts["balanced"][k], (x + y) / 2)

    def test_contrasts_and_robust_intervals(self):
        z = self.z.astype(float)
        point, boot, omit = c.effects(len(z), self.design)
        est = c.estimates(z, self.status, self.treat)
        np.testing.assert_allclose(est["balanced"]["change"], point @ z, atol=1e-12)
        np.testing.assert_allclose(
            est["balanced"]["omit_min_mean"], (omit @ z).min(axis=0), atol=1e-12
        )
        np.testing.assert_array_equal(np.diag(omit), 0.0)
        total = 0
        signs = []
        for one, zero, *_ in self.design.values():
            for g in (one, zero):
                total += np.var(z[g], axis=0, ddof=1) / (len(g) - 1)
            signs.append(z[one].mean(0) - z[zero].mean(0))
        delta = signs[1] - signs[0]
        row = est["difference"]
        np.testing.assert_allclose(delta, row["change"], atol=1e-12)
        np.testing.assert_allclose(
            row["hc3_low"],
            delta - t.ppf(0.975, len(z) - 4) * np.sqrt(total),
            atol=1e-12,
        )
        np.testing.assert_allclose(boot[:, self.treat].sum(1), 1.0)

    def test_missing_at_both_extremes(self):
        z = self.z[:, 2]
        limits = c.bounds(z, self.design, 2, 1)
        for u1, u0 in [(1, 0), (2, 1)]:
            row = limits[
                (limits.treated_former == u1) & (limits.control_former == u0)
            ].iloc[0]
            for key, (one, zero, *_) in self.design.items():
                kt, kc = (u1, u0) if key == "former" else (2 - u1, 1 - u0)
                for col, b in [("high", 90), ("low", -90)]:
                    i = np.append(z[one], [b] * kt)
                    j = np.append(z[zero], [-b] * kc)
                    frac = 0.5 + 0.5 * np.sign(i[:, None] - j).mean()
                    self.assertAlmostEqual(frac, row[key + "_" + col])

    def test_drug_cosine_matches_explicit_resampling(self):
        v = a.unit(self.rng.normal(size=(8, 11)))
        x = self.rng.normal(size=(len(self.z), 11))
        for draws in [c.effects(len(x), self.design), other.trial_draws(self.treat)]:
            for w, y in zip(draws, c.align(x, v, *draws), strict=True):
                np.testing.assert_allclose(y, a.unit(w @ x) @ v.T, atol=1e-12)
            np.testing.assert_allclose(draws[-1].diagonal(), 0.0)
        with self.assertRaises(ValueError):
            c.align(np.ones_like(x), v, *draws)
        with self.assertRaises(ValueError):
            c.weights(2, self.rng)
        with self.assertRaises(ValueError):
            c.compare(np.full(self.z.shape, np.nan), self.design)

    def test_gene_omission_recomputes_center_and_length(self):
        x = self.rng.normal(size=111) + 7
        v = self.rng.normal(size=(6, len(x))) - 4
        leave = other.remove(x, v)
        for k in range(len(x)):
            np.testing.assert_allclose(
                leave[:, k],
                a.unit(np.delete(v, k, axis=1)) @ a.unit(np.delete(x, k)),
                atol=1e-12,
            )
        sets = np.array(
            [self.rng.choice(len(x), 15, replace=False) for _ in range(117)]
        )
        expected = np.stack([a.unit(v[:, g]) @ a.unit(x[g]) for g in sets], axis=1)
        np.testing.assert_allclose(other.resample(x, v, sets), expected, atol=1e-12)
        with self.assertRaises(ValueError):
            other.remove(x, np.ones_like(v))

    def test_ties_have_no_identity_credit(self):
        x = self.rng.normal(size=(17, 6))
        draws = other.trial_draws(self.treat)
        view = draws[0] @ x
        q, _ = other.identity(
            x,
            np.stack([view, view]),
            draws,
            0,
            pd.DataFrame({"key": ["b", "a"], "name": ["B", "A"]}),
        )
        self.assertEqual(q["first"], "A")
        self.assertEqual(q["rank"], 2)
        self.assertFalse(q["passed"])
        self.assertEqual(q["top_rate"], 0)


class LockedResults(unittest.TestCase):
    def test_primary_and_followup(self):
        u.run(None, None, True)
        other.run(None, None, True)
        decision = json.loads((p.P / "decision.json").read_text())
        self.assertFalse(
            decision["prefer_particle"]
            or decision["smoking"]
            or any(decision["identify"].values())
        )
        panel = other.read(other.OUT / "summary.csv")
        self.assertFalse(any(other.decision(panel).values()))
        with self.assertRaises(ValueError):
            other.decision(panel[panel.study.ne("DISARM")])
        q = other.read(p.P / "bounds.csv")
        q = q[(q.scale == "original") & q.consistent_with_baseline]
        self.assertEqual(set(q.treated_former), {2, 3, 4})
        self.assertTrue(q.control_former.eq(0).all())
        self.assertAlmostEqual(q.balanced_low.min(), 17 / 30)
        self.assertAlmostEqual(q.balanced_high.max(), 0.5 * (54 / 66 + 0.8))

    def test_independent_gene_check(self):
        axes, items, coverage, names = p.frozen()
        self.assertEqual((len(axes), len(items), len(names)), (72, 63, 9))
        genes = other.read(other.OUT / "genes.csv.gz")
        q = genes[
            (genes.study == "DISARM")
            & (genes.panel == "all")
            & (genes.state == "generated")
        ]
        self.assertFalse(q.gene.duplicated().any())
        self.assertEqual(len(q), 9912)
        self.assertEqual(q.loc[q.contribution_rank == 1, "gene"].item(), "VIM")
        self.assertFalse(coverage.loc[coverage.gene.eq("VIM"), "small"].item())
        self.assertAlmostEqual(q.absolute_share.sum(), 1.0)
        self.assertEqual(q.loc[q.gene.eq("VIM"), "rank"].item(), 8)
        prior = other.read(p.P / "ranks.csv")
        prior = prior[
            (prior.study == "DISARM")
            & (prior.selection == "all")
            & (prior.scale == "original")
            & (prior.drug == "budesonide")
            & (prior.state == "generated")
            & (prior.panel == "all")
        ]
        self.assertAlmostEqual(q["product"].sum(), prior.cosine.item())
        self.assertEqual(prior["rank"].item(), 1)
        self.assertEqual(prior.omit_top.item(), 36)


if __name__ == "__main__":
    unittest.main()
