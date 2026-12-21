"""No external data are needed for the conditioning and scoring regression checks."""

import unittest

import numpy as np
import pandas as pd
from conditional_eval import CHECKS, SHUFFLED, TARGET, P, c, decision, inputs, reverse
from conditional_eval import original as a


class Conditioning(unittest.TestCase):
    def test_curves(self):
        for m in (
            np.array([[0, 1], [2, 0], [2, 1], [3, 1], [5, 0]], float),
            np.array([[200, 0], [200, 1], [200, 0], [700, 0], [700, 1]], float),
        ):
            self.assertEqual(set(c.enumerated(m)), set(c.METRICS))
        with self.assertRaises(ValueError):
            c.separate(np.array([5]), np.array([1]), 1)
        with self.assertRaises(ValueError):
            c.separate([], np.array([1]), 0.4)

    def test_labels(self):
        x = np.array([[10, 1], [12, 0], [8, 1], [14, 0]], float)
        arms = [x, x + np.array([30.0, 0.0])]
        for mode in [c.KNOWN, c.JOINT]:
            mu, sd = c.moments(arms, mode)
            gen = c.batches(arms, mode, 22, mu, sd)
            for _ in range(2):
                v, y = next(gen)
                m = v.numpy() * sd + mu
                self.assertEqual(m.shape, (64, 2))
                self.assertEqual(y.bincount().tolist(), [32, 32])
                np.testing.assert_array_equal(m[:, 0] > 25, y.numpy())
                if mode == c.KNOWN:
                    np.testing.assert_array_equal(m[:, 1] > 25, y.numpy())
                    self.assertTrue((m[:, 1] > m[:, 0]).all())
                else:
                    np.testing.assert_array_equal(
                        np.rint(m[:, 1]), (np.rint(m[:, 0]) % 30 <= 10)
                    )

    def test_time_weights(self):
        raw = np.tile([100.0, 800.0], (c.N, 1))
        arm = np.array([[90, 1], [700, 0], [712, 0]])
        v, h = c.forecast(raw, arm, c.KNOWN)
        self.assertAlmostEqual(v[c.KNOWN]["risk700"], 1 / 3)
        self.assertAlmostEqual(v[c.KNOWN]["days700"], 500)
        self.assertEqual(h["beyond"], 0.5)
        self.assertEqual(h["negative"], 0)
        self.assertEqual(h["hard"], h["fractional"])
        raw[0, 0] = np.nan
        with self.assertRaises(ValueError):
            c.forecast(raw, arm, c.KNOWN)

    def test_decode_both(self):
        raw = np.tile([100.0, 0.49], (c.N, 1))
        v, _ = c.forecast(raw, np.array([[90, 1], [700, 0]]), c.JOINT)
        self.assertAlmostEqual(v["fractional"]["risk700"], 0.49)
        self.assertAlmostEqual(v["hard"]["risk700"], 0)
        raw[:, 1] = 0.5
        v, _ = c.forecast(raw, np.array([[90, 1], [700, 0]]), c.JOINT)
        self.assertAlmostEqual(v["hard"]["risk700"], 1)

    def test_training_subset(self):
        t = pd.DataFrame(
            {
                "row": np.arange(240),
                "day": np.arange(240),
                "arm": np.tile([0, 1], 120),
                "event": np.tile([0, 0, 1, 1], 60),
            }
        )
        for k in range(3):
            full = c.groups(t, k, "full", c.KNOWN)
            small = c.groups(t, k, "half", c.KNOWN)
            shuffled = c.groups(t, k, "full", c.SHUFFLE)
            for i in range(2):
                self.assertLess(set(small[i][:, 0]), set(full[i][:, 0]))
                self.assertEqual(len(full[i]), len(shuffled[i]))
            observed = set(np.vstack(full)[:, 0])
            self.assertEqual(set(np.vstack(shuffled)[:, 0]), observed)
            self.assertFalse(observed & set(t.loc[c.split(t) == k, "day"]))
            self.assertNotEqual(set(full[0][:, 0]), set(shuffled[0][:, 0]))

    def test_stable_grader(self):
        for name in [a.FINAL, TARGET, SHUFFLED, "pooled", "arm"]:
            self.assertEqual(reverse(reverse(name)), name)
        self.assertEqual(reverse(TARGET), a.FINAL)
        self.assertNotEqual(reverse(a.FINAL), a.FINAL)

    def test_censor_weights(self):
        d = pd.DataFrame({"day": [2, 3, 4, 8], "event": [1, 0, 1, 0]})
        e, w, g = a.weights(d, 4, d)
        np.testing.assert_array_equal(e, [1, 0, 1, 0])
        np.testing.assert_allclose(w, [1, 0, 1.5, 1.5])
        self.assertAlmostEqual(g, 2 / 3)
        with self.assertRaises(ValueError):
            a.weights(d, 9, d)

    def test_require_all_comparisons(self):
        targets = [*CHECKS, TARGET, SHUFFLED]
        q = pd.DataFrame(
            {
                "size": "full",
                "model": targets,
                "average": 0.2,
                "low": 0.01,
                "high": 0.04,
                "advantage": 0.02,
                "brier365": 0.2,
                "brier700": 0.2,
                "relative_gain": 0.1,
                "passes": True,
            }
        )
        q.loc[q.model == TARGET, ["low", "high", "advantage", "relative_gain"]] = 0.0
        q.loc[q.model == TARGET, ["brier365", "brier700", "average"]] = 0.18
        self.assertTrue(decision(q)["next_dataset"])
        s = q.copy()
        s.loc[s.model == SHUFFLED, "average"] = 0.18
        self.assertFalse(decision(s)["next_dataset"])
        for baseline in CHECKS:
            w = q.copy()
            w.loc[w.model == baseline, ["low", "passes"]] = [0.0, False]
            self.assertFalse(decision(w)["next_dataset"])
        q.loc[q.model == "arm", ["brier365", "passes"]] = [0.17, False]
        self.assertFalse(decision(q)["next_dataset"])

    def test_lock_and_coverage(self):
        x = c.frozen()
        self.assertEqual(len(inputs(x)), 372)
        with self.assertRaises(ValueError):
            inputs(x.iloc[1:])
        with self.assertRaises(ValueError):
            inputs(pd.concat([x, x.iloc[:1]]))
        with self.assertRaises(ValueError):
            inputs(x.assign(days365=500.0))
        old = pd.read_csv(c.HERE / "brier.csv")
        fresh = pd.read_csv(P / "brier.csv", float_precision="round_trip")
        self.assertEqual(len(fresh), 62)
        match = old.merge(fresh, on=["size", "model"], validate="1:1")
        self.assertEqual(len(match), 14)
        np.testing.assert_allclose(match.average_x, match.average_y, rtol=0, atol=1e-15)
        result = decision(fresh)
        self.assertTrue(result["beats_shuffle"] and result["both_horizons"])
        self.assertFalse(result["next_dataset"])
        self.assertFalse(any(result["passes"].values()))
