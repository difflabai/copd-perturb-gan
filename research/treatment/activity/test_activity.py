"""Tests on constructed participant data or published aggregates only."""

import unittest

import numpy as np
import pandas as pd

from estimates import binary, bounds, fit, holm
from joint import forecasts, threshold
from learn import estimate, splits
from trials import FEATURES, HERE


def read(name):
    return pd.read_csv(HERE / (name + ".csv"))


class Activity(unittest.TestCase):
    def test_sign(self):
        frame = pd.DataFrame(
            {
                "walk": [100] * 4,
                "walk_post": [125, 200, 124, 126],
                "cat": [2] * 4,
                "cat_post": [0, 4, 0, 0],
            }
        )
        self.assertEqual(threshold(frame).tolist(), [1, 0, 0, 1])

    def test_binary_symmetry(self):
        u = binary(11, 12, 12, 20)
        v = binary(12, 20, 11, 12)
        self.assertAlmostEqual(u["lo"], -v["hi"])
        self.assertAlmostEqual(u["hi"], -v["lo"])
        self.assertTrue(np.isfinite(binary(5, 5, 0, 6)["lo"]))

    def test_attrition(self):
        a, w, b = bounds("acbt", "both", 17, 25, 4, 26)
        self.assertEqual((w["extra_success"], w["control_success"]), (17, 7))
        self.assertEqual((b["extra_success"], b["control_success"]), (21, 4))
        self.assertAlmostEqual(w["difference"], 10 / 29)
        self.assertGreater(a["difference"], w["difference"])
        self.assertGreater(w["lo"], 0)
        with self.assertRaises(ValueError):
            bounds("acbt", "invalid", 4, 31, 6, 26)

    def test_holm(self):
        self.assertTrue(np.allclose(holm([0.4, 0.001, 0.3]), [0.6, 0.003, 0.6]))
        self.assertEqual(len(holm([])), 0)

    def test_centered_ancova(self):
        x = np.tile(np.arange(8), 2)
        a = np.repeat([0, 1], 8)
        y = x + 12 * a + 0.3 * (x - 3.5) * a + np.cos(x)
        for q in [None, True]:
            r = fit(x, y, a, bool(q))
            self.assertAlmostEqual(r["diff"], 12)
            self.assertGreater(r["hi"], r["diff"])
            self.assertLess(r["lo"], r["diff"])

    def test_no_followup_features(self):
        for key in ["acbt", "imt", "steps"]:
            self.assertEqual(FEATURES[key][0], "walk")
            self.assertFalse(
                set(FEATURES[key]) & {"predicted", "bode", "extra", "subject"}
            )
            self.assertFalse(any(z.endswith("post") for z in FEATURES[key]))

    def test_held_participants(self):
        a = np.repeat([0, 1], [26, 25])
        memory = [set()] * len(a)
        for thirds in (1, 2, 3):
            for train, i in splits(a, thirds):
                self.assertNotIn(i, train)
                self.assertEqual(set(a[train]), {0, 1})
                self.assertLessEqual(memory[i], set(train))
                memory[i] = set(train)
                if thirds == 3:
                    self.assertEqual(len(train), len(a) - 1)

    def test_constant_arm_effect(self):
        a = np.tile([1, 0], 9)
        x = np.column_stack([np.repeat(np.arange(9), 2), np.ones(18)])
        y = 2 + 3 * a
        p, v = estimate(x, a, y, np.array([5, 1]), 1, trees=3)
        self.assertAlmostEqual(p["arm"], 5)
        self.assertAlmostEqual(p["interaction"], p["same_main"])
        self.assertAlmostEqual(v, 3)

    def test_external_group_unseen(self):
        rng = np.random.default_rng(7)
        x = pd.DataFrame(
            rng.normal(size=(60, len(FEATURES["acbt"]))), columns=FEATURES["acbt"]
        )
        x["extra"] = np.tile([1, 0], 30)
        x["female"] = np.repeat([1, 0], 30)
        x["walk_post"] = x.walk + np.tile([40, 40, 15], 20)
        x["cat_post"] = x.cat - 3
        p = forecasts(x, 1)
        x.loc[x.female == 1, "walk_post"] = -2
        q = forecasts(x, 1)
        for k in p:
            np.testing.assert_allclose(p[k], q[k])

    def test_no_walking_benchmark(self):
        w = read("effects").query("endpoint=='walk'")
        self.assertTrue((w["diff"] < 25).all())
        self.assertTrue((w.omit_max < 25).all())
        self.assertAlmostEqual(
            float(w.query("trial=='acbt'")["diff"].iloc[0]), 359.72 - 340.18, places=2
        )

    def test_recovered_counts(self):
        t = (
            read("responses")
            .query("trial=='acbt' and endpoint=='walk25_cat2'")
            .set_index("missing")
        )
        self.assertAlmostEqual(t.loc["available", "difference"], 17 / 25 - 4 / 26)
        self.assertAlmostEqual(t.loc["worst", "difference"], 10 / 29)
        self.assertEqual(
            int(read("fragility").query("lo<=0").additional_flips.min()), 3
        )
        f = read("source_check").query("metric=='recorded_ratio_at_least_70'")
        self.assertEqual(f.reconstructed.sum(), 11)

    def test_no_individual_step_fit(self):
        s = read("step_check").query("arm=='target' and lines==38")
        self.assertFalse(s.all_within_50.any())
        self.assertNotIn("steps", set(read("prediction").trial))


if __name__ == "__main__":
    unittest.main()
