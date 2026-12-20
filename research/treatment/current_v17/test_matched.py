"""Isolate donors and challenge both the direction and the matching calculation."""

import sys
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd

with patch.object(sys, "path", list(sys.path)):
    import matched_predict as pred
    import matched_trial as mt
    from matched_predict import MAP, PG, RAW, a, d, fit


def experiment(seed=31):
    rng = np.random.default_rng(seed)
    donors = np.array([1, 2, 3, 4, 1, 2, 4])
    hours = np.array([24] * 4 + [6] * 3)
    base = rng.normal(size=(7, 280))
    value = (
        base + rng.normal(size=base.shape) + np.array([3, 2, 1, 0, -3, -2, -1])[:, None]
    )
    return fit.Pairs(
        d.AZM, np.asarray([f"X{i}" for i in range(280)]), donors, hours, base, value
    )


class Data(unittest.TestCase):
    def test_primary_and_incremental(self):
        z = pred.contrasts(dict(zip(d.ARMS, [4, 9, 6, 14], strict=True)))
        self.assertEqual(z[d.BUD], 5)
        self.assertEqual(z[d.ADD], 8)
        self.assertEqual(z["interaction"], 3)

    def test_correct_donors(self):
        p = experiment()
        p.validate()
        expected = (
            p.delta()[3]
            + np.mean(p.delta()[[0, 4]], axis=0)
            + np.mean(p.delta()[[1, 5]], axis=0)
            + p.delta()[2]
        ) / 4
        expected += (p.delta()[6] - p.delta()[3]) / 8
        np.testing.assert_allclose(pred.average(p, [1, 2, 3, 4]), expected)
        np.testing.assert_allclose(
            pred.average(p, [1, 2, 3, 4], 24), p.delta()[:4].mean(0)
        )
        np.testing.assert_allclose(
            pred.average(p, [1, 2, 3, 4], 6), p.delta()[4:].mean(0)
        )
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            replace(p, time=np.full_like(p.time, 6)).validate()
        with self.assertRaisesRegex(ValueError, "No such"):
            fit.build(p, 5)

    def test_every_held_record_can_change(self):
        p = experiment()
        for person in np.unique(p.donor):
            f = fit.build(p, person)
            q = experiment()
            q.active[q.donor == person] *= 1.0e6
            q.control[q.donor == person] *= -1.0e6
            g = fit.build(q, person)
            self.assertEqual(f.space.signature(), g.space.signature())
            self.assertFalse(np.isin(person, f.space.train))
            self.assertEqual(len(f.space.train), 3)
            for name in ("direct", "projected", "loading"):
                np.testing.assert_allclose(
                    getattr(f, name), getattr(g, name), rtol=0, atol=1e-12
                )
            np.testing.assert_allclose(
                f.direct, pred.average(p, f.space.train), rtol=0, atol=1e-12
            )
        tr = list(pred.curve(p, 1, 6))
        self.assertEqual([v["subsets"] for v in tr], [3, 3, 1])

    def test_support_treated_minus_control(self):
        f = fit.build(experiment(), 3)

        def load(sp, arm, seed):
            z = np.zeros((2, 64, 8))
            z[0, :, 1] = 1
            z[1, :, 1] = 2 if seed == a.SEEDS[0] else 4
            return {f"support_{s}": z for s in a.STEPS}

        with patch.object(fit, "load", side_effect=load):
            result = pred.supported(f)
        np.testing.assert_allclose(result[PG], 2 * f.loading[1])
        np.testing.assert_allclose(result[RAW], f.direct)
        np.testing.assert_allclose(result[MAP], f.projected)


class Trial(unittest.TestCase):
    def test_drop_gene_against_literal_removal(self):
        rng = np.random.default_rng(93)
        y = rng.normal(size=13) + 12.0
        axes = rng.normal(size=(13, 7)) + 6.0
        result = mt.deletion(y, axes)
        for j in range(len(y)):
            keep = np.arange(len(y)) != j
            np.testing.assert_allclose(
                result[:, j],
                [np.corrcoef(y[keep], v[keep])[0, 1] for v in axes.T],
                rtol=0,
                atol=1e-13,
            )
        with self.assertRaises(ValueError):
            mt.deletion(np.r_[100.0, np.zeros(12)], axes)

    def test_restricted_panel(self):
        z = mt.shared([["B", "A", "C"], ["A", "B", "D"]], 2)
        self.assertEqual(list(z), ["A", "B"])
        with self.assertRaises(ValueError):
            mt.shared([z, ["C", "B"]], 2)
        with self.assertRaisesRegex(ValueError, "Missing"):
            mt.check_panel(pd.DataFrame({"x": [np.nan, 1.0]}, index=z), z)

    def test_exact_and_swapped_scores(self):
        # Both arms change. Use the difference of mean changes.
        rng = np.random.default_rng(901)
        k = np.array([True, True, True, False, False, False])
        chip = np.zeros(len(k), int)
        draws = mt.az.weights(k, chip)
        base = rng.normal(size=(6, 20))
        x = pd.DataFrame(base, columns=[f"G{i}" for i in range(20)])
        effect = draws[0] @ base
        cols = {
            name + "_" + rule: sgn * effect
            for name, sgn in [(d.ADD, 1), (d.AZM, -1), (d.BUD, 1)]
            for rule in mt.PAIRED
        }
        table = pd.DataFrame(cols, index=x.columns)
        for key, sgn in [(mt.B, 1), (mt.A, -1), (mt.C, 1)]:
            q = SimpleNamespace(data=x, draws=draws, key=key)
            _, pairs, _ = mt.evaluate(q, (k, chip), table, x.columns, {}, None)
            for v in pairs:
                self.assertAlmostEqual(v["correct"], sgn)
                self.assertAlmostEqual(v["margin"], 2 * sgn)
                self.assertAlmostEqual(v["gain"], 0)
                self.assertTrue(
                    v["target"].startswith({mt.A: d.AZM, mt.B: d.ADD, mt.C: d.BUD}[key])
                )
                self.assertEqual(v["assignments"], 20)
                self.assertAlmostEqual(v["p"], 2 / 20)


if __name__ == "__main__":
    unittest.main()
