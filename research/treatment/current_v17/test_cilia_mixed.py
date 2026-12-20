"""Guard the paired refit and its limit on interpreting drug predictions."""

import json
import sys
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

with patch.object(sys, "path", list(sys.path)):
    import cilia_chart as chart
    import cilia_eval as ce
    import cilia_fit as c
    import cilia_trial as ct


class PairTraining(unittest.TestCase):
    def test_two_states_and_unused_donors_are_excluded(self):
        rng = np.random.default_rng(83)
        x = pd.DataFrame(
            rng.normal(size=(24, 260)),
            columns=["FOXJ1", *[f"g{i}" for i in range(259)]],
        )
        for size in (6, 8, 12):
            a = c.pm.build(x, 0, size)
            omit = np.setdiff1d(np.arange(12), a.train)
            self.assertTrue(set(a.hold) <= set(omit))
            y = x.copy()
            y.iloc[np.r_[omit, omit + 12]] *= 1e5
            b = c.pm.build(y, 0, size)
            for key in (
                "features",
                "train",
                "hold",
                "direct",
                "mean",
                "loadings",
                "ridge",
            ):
                if key in ("features", "train", "hold"):
                    np.testing.assert_array_equal(getattr(a, key), getattr(b, key))
                else:
                    np.testing.assert_allclose(
                        getattr(a, key), getattr(b, key), rtol=0, atol=1e-12
                    )
            np.testing.assert_allclose(
                a.direct, (x.values[a.train + 12] - x.values[a.train]).mean(0)
            )

    def test_development_direction(self):
        state = {
            "support_750": np.array(
                [[[1, 4], [1, 1]], [[3, 0], [1, 1]]], dtype=np.float32
            )
        }
        np.testing.assert_allclose(
            ce.mean_shift(state, 750, np.array([[2, -1, -1], [1, 0, 1]])), [0, -1, -3]
        )

    def test_treated_minus_control(self):
        x = np.array([[1.0, 2, 5], [2, 4, 0], [1, 3, 7]])
        d = np.array([[-3.0, 2], [1, -2], [2, 3]])
        draws = np.array([[1.0, -1, 0], [0.5, -1, 0.5]])
        z, r, replay, _ = ct.estimate(x, draws[1], d)
        for result, w in zip(replay(draws), draws, strict=True):
            np.testing.assert_allclose(
                result, [np.corrcoef(w @ x, v)[0, 1] for v in d.T]
            )
        np.testing.assert_allclose(r, replay(draws)[1])
        np.testing.assert_allclose(replay(-draws), -replay(draws))
        np.testing.assert_allclose(z / r, np.std(draws[1] @ x) * np.sqrt(3))
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            ct.estimate(x, draws[1], np.ones_like(d))
        with self.assertRaisesRegex(ValueError, "Empty"):
            replay(np.zeros_like(draws))


class Evidence(unittest.TestCase):
    def test_complete(self):
        s = c.read("summary.csv")
        t = c.read("training.csv")
        self.assertEqual(set(t["limit"]), {6, 8, 12})
        self.assertEqual(len(t), 4 * 3 * 2 * 3 * 3)
        self.assertFalse(t.duplicated(["limit", "fold", "model", "step", "seed"]).any())
        x = c.read("choices.csv.gz")
        self.assertEqual(len(x), 3 * 8 * 15 * 4)
        self.assertFalse(x.duplicated(["limit", "check", "rule", "drug"]).any())
        self.assertTrue(x.high_disruption_reported.all())
        self.assertTrue(x.registered.eq("unknown").all())
        self.assertTrue((x.low_fraction > x.high_fraction).all())
        f = x[x["limit"].eq(12) & x.check.eq("full")]
        votes = f.groupby("rule").selected_low.sum().to_dict()
        for k, n in [
            ("lower", 4),
            ("pg3000", 1),
            ("direct", 3),
            ("mixed17", 3),
            ("mixed21", 3),
        ]:
            self.assertEqual(votes[k], n)
        miss = x[x.rule.eq("mixed21") & ~x.selected_low]
        self.assertEqual(len(miss), 24)
        self.assertEqual(set(miss.drug), {"MK-0752"})
        v = ce.decide(s, t, x)
        self.assertEqual(json.loads((c.OUT / "decision.json").read_text()), v)
        self.assertTrue(v["control"])
        self.assertFalse(v["transfer"] or v["beat_exposure_rule"])
        self.assertEqual(v["eligible_pairs"], 0)
        self.assertEqual(chart.PATH.read_text().strip(), chart.render().strip())

    def test_processing_control(self):
        x = c.read("quercetin.csv")
        a = x[x.rule.eq("mixed21")]
        self.assertFalse(a.duplicated(["donor", "contrast"]).any())
        for k, n, pos in [("reprocessed_vehicle", 7, 4), ("quercetin", 8, 8)]:
            v = a.loc[a.contrast.eq(k), "cosine"]
            self.assertEqual(len(v), n)
            self.assertEqual(sum(v > 0), pos)


if __name__ == "__main__":
    unittest.main()
