import unittest

import pandas as pd

from alveolar_trials import HERE, assess, selections
from populations import combine


class Tests(unittest.TestCase):
    def test_same_trials(self):
        a = pd.read_csv(HERE / "alveolar_scores.csv", float_precision="round_trip")
        b = pd.read_csv(HERE / "targets.csv", float_precision="round_trip")
        pd.testing.assert_frame_equal(
            a[["trial", "parent", "name"]], b[["trial", "parent", "name"]]
        )
        for k in ["direct", "conditional", "separate", "empirical", "covered"]:
            self.assertTrue(a["basal_" + k].eq(b[k]).all())
        self.assertEqual(
            (sum(a.covered), sum(a.detected), sum(a.basal_covered)), (21, 20, 17)
        )
        b["outcome"] = "unknown"
        t, chosen = selections(a, b)
        self.assertTrue(chosen.outcome.eq("unknown").all())
        with self.assertRaises(ValueError):
            selections(a, b.iloc[:-1])
        e = pd.read_csv(HERE / "alveolar_errors.csv")
        r, c, d, g = assess(t, e)
        self.assertTrue(r.chosen_unknown.round(10).eq(5).all())
        self.assertFalse(g.advance.any())
        self.assertFalse(g.better_rna.any())
        self.assertTrue(c.gain_min.le(0).all() and c.gain_max.ge(0).all())
        self.assertEqual(len(d), 21 * 8)
        with self.assertRaises(ValueError):
            assess(t, e.iloc[1:])

    def test_groups(self):
        review = pd.read_csv(HERE / "groups.csv", keep_default_na=False)
        ids = review[["trial"]]
        self.assertEqual(len(combine(ids, review)), 21)
        for invalid in (
            review.iloc[1:],
            pd.concat([review, review]),
            review.assign(population=" "),
        ):
            with self.assertRaises(ValueError):
                combine(ids, invalid)
