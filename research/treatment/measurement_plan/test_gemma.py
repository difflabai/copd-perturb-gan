"""Tests for the one-concentration historical comparison."""

import unittest

import numpy as np
import pandas as pd

from gemma_check import qualifies
from gemma_features import NETWORK, fold_groups, stack
from gemma_inputs import select
from gemma_rank import order


class SeparatedTraining(unittest.TestCase):
    def setUp(self):
        self.fold = np.repeat([0, 1, 2, 3, 4, -1], 2)
        self.x = pd.DataFrame(
            {"fold": self.fold, "label": np.arange(12.0), "family": self.fold}
        )
        rng = np.random.default_rng(255)
        self.states = {k: rng.normal(size=(12, 5)) for k in NETWORK}

    def test_training_uses_only_earlier_search_folds(self):
        allowed = [{1, 2}, {0, 2}, {0, 1}, {0, 1, 2}, {0, 1, 2, 3}, set(range(5))]
        for (train, test), seen, hold in zip(
            fold_groups(self.fold), allowed, [0, 1, 2, 3, 4, -1], strict=True
        ):
            self.assertEqual(set(self.fold[train]), seen)
            self.assertEqual(set(self.fold[test]), {hold})
            self.assertEqual(len(test), 2)

    def test_reserved_outcomes_never_affect_any_prediction(self):
        x = self.x
        baseline = stack(x, self.states)
        for held in [np.nan, 1e8]:
            different = x.copy()
            different.loc[x.fold.lt(0), "label"] = held
            same = stack(different, self.states)
            for method in NETWORK.values():
                np.testing.assert_array_equal(baseline[method], same[method])

    def test_block_relatives_and_guard_against_missing_folds(self):
        self.x.loc[self.x.fold.lt(0), "family"] = 3
        with self.assertRaisesRegex(ValueError, "families"):
            stack(self.x, self.states)
        with self.assertRaisesRegex(ValueError, "Fold labels"):
            list(fold_groups(self.fold[:8]))


class Decisions(unittest.TestCase):
    def test_eligibility_references_then_amount(self):
        t = pd.DataFrame({"key": list("aabbcc"), "pert_dose": [1, 2, 3, 4, 3, 4]})
        sources = pd.concat([t.assign(line="A"), t.iloc[[2]].assign(line="B")])
        chosen = select(t, sources, ["a"])
        self.assertEqual(chosen.key.tolist(), ["b", "c"])
        self.assertEqual(chosen.pert_dose.tolist(), [3, 4])
        with self.assertRaisesRegex(ValueError, "paired"):
            select(t, sources, [])
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            select(t, sources[sources.key.ne("c")], ["a"])

    def test_exact_ties_use_key(self):
        ranks = order(
            pd.DataFrame({"key": list("cba"), "score": [0.1, 0.2, 0.2]}), ["score"]
        )
        self.assertEqual(ranks["Rank score"].tolist(), [3, 2, 1])

    def test_every_prespecified_condition(self):
        r = {
            "families": 30,
            "extra": 2,
            "new_families": 2,
            "extra_warnings": 0,
            "extra_missing": 0,
            "lo": 0.001,
        }
        self.assertTrue(qualifies(r))
        for key, value in {
            "families": 29,
            "extra": 1,
            "new_families": 1,
            "extra_warnings": 1,
            "extra_missing": 1,
            "lo": 0,
        }.items():
            self.assertFalse(qualifies({**r, key: value}), key)


if __name__ == "__main__":
    unittest.main()
