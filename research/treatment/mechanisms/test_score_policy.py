import unittest

import numpy as np
import pandas as pd

from choose_policy import FIXED, HARD, label
from controllers import PRIMARY
from propose import DIM, DRAW
from score_policy import gate, metrics, omit
from variation import spread


class TestEnd(unittest.TestCase):
    def setUp(self):
        keys = [str(i) for i in range(20)]
        target = ["pass"] * 3 + ["fail"] * 17
        self.t = pd.DataFrame(
            {
                "family": keys,
                "growth": "clear",
                "target_outcome": target,
                "lower_outcome": target,
                "supported": np.arange(20) < 3,
                "check_first": np.arange(20) < 3,
                "target": np.arange(20) * 0.01,
            },
            index=keys,
        )
        self.choices = {k: keys[10:] for k in FIXED}
        for seed in (22, 251):
            self.choices[label(PRIMARY, seed)] = keys[:10]
            for k in HARD:
                self.choices[label(k, seed)] = keys[10:]

    def decision(self):
        return gate(metrics(self.choices, self.t), omit(self.t, self.choices))

    def test_compare(self):
        self.assertTrue(self.decision()["supports_independent_test"])
        self.t.loc["10":"11", "target_outcome"] = "unknown"
        self.assertEqual(self.decision()["minimum_margin"], 1)
        self.assertFalse(self.decision()["supports_independent_test"])

    def test_families(self):
        self.assertEqual(self.decision()["after_one_family_removed"], 2)
        self.t.loc["0":"2", "family"] = "a"
        self.assertEqual(self.decision()["after_one_family_removed"], 0)

    def test_repeated_slot(self):
        self.choices[PRIMARY] = ["0"] * 10
        with self.assertRaises(ValueError):
            metrics(self.choices, self.t)

    def test_harm(self):
        self.t.loc["0", "growth"] = "warning"
        with self.assertRaises(ValueError):
            metrics(self.choices, self.t)
        self.t.loc["0", "check_first"] = False
        x = metrics(self.choices, self.t)
        self.assertEqual(x.loc[PRIMARY, "hit_warnings"], 1)
        self.assertEqual(x.loc[PRIMARY, "clear_both"], 2)

    def test_variation(self):
        rng = np.random.default_rng(4)
        z = rng.uniform(-0.005, 0.005, size=(DRAW, DIM))
        z[:, 0] = 0.1
        e = rng.uniform(-0.12, 0.12, size=(20, DIM))
        out = spread(z, e)
        np.testing.assert_allclose(out.mean(0), e.mean(0), atol=1e-8)
        np.testing.assert_allclose(out.std(0)[1:], e.std(0)[1:], atol=1e-8)
        self.assertAlmostEqual(out.std(0)[0], 0.0)
