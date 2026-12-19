"""Limit the release comparison to the planned input data, search and scoring rule."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

import proposal_fit as pf
from gemma_features import COLS
from proposal_freeze import CONTROLS, REF, choose, model, verify_run
from proposal_model import (
    RELEASE,
    SEEDS,
    TRIAL,
    WHEEL,
    energy,
    examples,
    metrics,
    summarize,
)
from proposal_score import (
    BASE,
    FAMILY,
    FOLDS,
    HEAD,
    active_groups,
    decide,
    eligible,
    held_credit,
)


class ProposalTests(unittest.TestCase):
    def test_no_test_scores_in_choice(self):
        f = pf.folder("copd", "full")
        x = pf.features(f)
        v = examples(22)
        old = choose(x, v)
        x.loc[x.fold.lt(0), COLS] = 1e3
        pairs = choose(x, v)
        np.testing.assert_array_equal(old[0], pairs[0])
        self.assertEqual(old[1], pairs[1])
        held = x.fold.lt(0)
        x.loc[held, "label"] = 1
        with TemporaryDirectory() as work:
            p = Path(work)
            x.to_csv(p / "features.csv", index=False)
            with self.assertRaises(ValueError):
                pf.features(p)
            x.loc[held, "label"] = np.nan
            x.loc[held, "family"] = x.loc[~held, "family"].iloc[0]
            x.to_csv(p / "features.csv", index=False)
            with self.assertRaises(ValueError):
                pf.features(p)

    def test_energy_and_out_of_range(self):
        v = examples(22)
        self.assertAlmostEqual(energy(v, v[::-1]), 0)
        self.assertGreater(energy(v, v.mean(0, keepdims=True)), 0)
        z = np.full_like(v, 2.0)
        scored = metrics(v, z)
        self.assertEqual(scored["outside"], 1)
        self.assertAlmostEqual(scored["energy"], energy(v, np.ones_like(z)))

    def test_rate_uses_both_seeds(self):
        records = [
            {
                "arm": arm,
                "seed": seed,
                "status": "completed",
                "steps": [{"step": 1200, "energy": 0.5}],
            }
            for arm in TRIAL
            for seed in SEEDS
        ]
        self.assertEqual(summarize(records), "v21-1")
        for r in records:
            if r["arm"] == "v21-1":
                r["steps"][-1]["energy"] = 0.01
            if r["arm"] == "v21-1" and r["seed"] == 22:
                r["status"] = "LinAlgError"
        self.assertEqual(summarize(records), "v21-2")
        with self.assertRaises(ValueError):
            summarize(records[1:])

    def test_no_completed_fit_after_failure(self):
        v = examples(22)
        r = {
            "arm": REF,
            "seed": 22,
            "wheel": WHEEL,
            "release": RELEASE,
            "config": list(TRIAL[REF]),
            "status": "LinAlgError",
            "failed_at": 101,
            "steps": [dict(step=0, latent_spread=1, raw=v.tolist(), **metrics(v, v))],
        }
        self.assertEqual(list(verify_run(r, REF, 22, v)), [0])
        with self.assertRaises(ValueError):
            verify_run({**r, "status": "completed"}, REF, 22, v)
        with self.assertRaises(ValueError):
            verify_run({**r, "failed_at": 350}, REF, 22, v)

    def test_partial_fit_uses_common_folds_only(self):
        arms = [REF, "v17-linear"]
        complete = pd.DataFrame(
            [
                {
                    "study": "copd",
                    "split": f"fold_{i}",
                    "arm": arm,
                    "seed": seed,
                    "status": "completed",
                }
                for i in FOLDS
                for arm in arms
                for seed in SEEDS
            ]
        )
        pred = pd.DataFrame({"fold": list(FOLDS)})
        for arm in [*arms, *CONTROLS]:
            for seed in SEEDS:
                pred[model(arm, seed)] = 1.0
        complete.loc[3, "status"] = "LinAlgError"

        def groups():
            return list(active_groups("copd", FAMILY, arms, complete, pred))

        with self.assertRaises(ValueError):
            groups()
        pred.loc[0, "v17-linear 251"] = np.nan
        full, part = groups()
        self.assertEqual(part[1], FOLDS[1:])
        self.assertNotIn("v17-linear 251", full[2])
        self.assertTrue(set(full[2]) < set(part[2]))

    def test_credit_and_uncertainty(self):
        actual = pd.DataFrame({"minimum_order": [0, 1, -1, -1, -1]})
        pred = pd.DataFrame({"A": [1, 0, -1, 2, -3]})
        a = held_credit(actual, pred, ["A"])
        np.testing.assert_allclose(a.A, [np.nan, 0.5, 1, 0, 1], equal_nan=True)
        self.assertFalse(eligible(np.array([0.8, 0.5, 0.6, 0.8]), 0.6, True)["passes"])
        self.assertFalse(eligible(np.array([0.61, 0.7, 0.7]), 0.6, True)["passes"])
        self.assertTrue(eligible(np.array([0.8, 0.7, 0.7]), 0.6, True)["passes"])

    def test_must_win_both_seeds_and_have_enough_families(self):
        arm = "v21-linear"
        a = pd.DataFrame(
            [
                {
                    "study": "alz",
                    "test": HEAD,
                    "scope": "complete",
                    "rule": "highest",
                    "group": "all",
                    "weight": "drugs",
                    "primary": True,
                    "families": 30,
                    "arm": arm,
                    "seed": s,
                    "passes": True,
                    "reference": ref,
                }
                for s in SEEDS
                for ref in ["chance", *BASE, *(model(c, s) for c in [REF, *CONTROLS])]
            ]
        )
        comp = pd.DataFrame(
            [
                {
                    "study": "alz",
                    "arm": arm,
                    "seed": s,
                    "split": "full",
                    "status": "completed",
                }
                for s in SEEDS
            ]
        )

        def evaluate():
            return decide(a, comp, [arm]).iloc[0]

        self.assertTrue(evaluate().generator)
        a["families"] = 29
        self.assertFalse(evaluate().ordering)
        a["families"] = 30
        a.loc[a.reference.eq("Gaussian 251"), "passes"] = False
        self.assertTrue(evaluate().ordering)
        self.assertFalse(evaluate().generator)
        comp.loc[0, "status"] = "LinAlgError"
        self.assertFalse(evaluate().ordering)


if __name__ == "__main__":
    unittest.main()
