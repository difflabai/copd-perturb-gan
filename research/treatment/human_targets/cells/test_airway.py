"""Regression checks for unavailable contrasts and treatment or outcome leakage."""

import unittest

import numpy as np
import pandas as pd

import airway as a
import brushing as b


class LungChecks(unittest.TestCase):
    def test_repeated_id_is_rejected(self):
        pair = [pd.DataFrame({"x": [1.0]}, index=[1])] * 2
        with self.assertRaises(AssertionError):
            a.observed("A", "B", "C", "D", pair, ["x"], None)

    def test_no_replacement(self):
        eligible = pd.read_csv(a.HERE / "atlas_eligibility.csv")
        no = eligible[eligible.group == "smoking_history"]
        self.assertTrue(no.n_control.eq(0).all())
        self.assertFalse(no.estimable.any())
        table = pd.read_csv(a.HERE / "by_gene.csv")
        self.assertFalse(table.group.eq("smoking_history").any())
        scores = a.score(table)
        result = a.decision(table, scores)
        self.assertFalse(result.consistent.any() or result.passes.any())
        self.assertFalse(result.at[0, "covered"])
        self.assertTrue(scores.loc[scores.source == "GSE136831", "mse"].isna().all())

    def test_baseline_and_pair_counts(self):
        obs = pd.read_csv(a.HERE / "pairs.csv").set_index("gene")
        self.assertTrue(obs.n_pairs.eq(8).all())
        np.testing.assert_allclose(
            obs.vehicle_gap + obs.change, obs.treated_gap, atol=1e-9
        )
        self.assertEqual(obs.at["ALDH2", "increased"], 5)
        self.assertFalse(obs.at["ALDH2", "closer"])

    def test_weights_come_from_training(self):
        axes = b.axes()
        self.assertEqual(axes.shape, (4, 9))
        self.assertTrue((axes.ALDH2 == [1, 0, 0, 0]).all())
        self.assertGreater(axes.loc["ALDH2", "AT2_separate"], 0)
        self.assertLess(axes.loc["ALDH2", b.PRIMARY], 0)

    def test_covariates_exclude_spiro(self):
        c = pd.DataFrame(
            {
                "age": [61, 69, 80],
                "male": [0, 0, 1],
                "current": [0, 1, 1],
                "pack_years": [10, np.nan, 40],
                "copd": [1, 0, 1],
                "asthma": [0, 0, 1],
                "fev1_pct": [32.0, 104.0, 61.0],
            }
        )
        d = b.covariate(c)
        c.fev1_pct = 0
        np.testing.assert_array_equal(d, b.covariate(c))
        self.assertEqual(d[1, 5], 25)
        self.assertEqual(d[1, -1], 1)

    def test_locked_results(self):
        r = {
            k: pd.read_csv(a.HERE / (k + ".csv"))
            for k in ["brushing", "direction", "clinical_difference", "slopes"]
        }
        verdict = b.decision(r)
        self.assertFalse(verdict.passes.item())
        t = r["brushing"].query("gene=='ALDH2'")
        self.assertEqual(set(t.n_copd), {16, 33, 49})
        f = r["slopes"]
        self.assertEqual(len(f), 9 * 3 * 50)
        self.assertEqual(set(f.model), set(b.axes()))
        z = pd.read_csv(a.HERE / "biopsies.csv")
        self.assertEqual(len(z), 63)
        np.testing.assert_allclose(b.tests.biopsy.holm(z.p), z.holm)

    def test_context_restored(self):
        before = list(b.tests.MODELS)
        with self.assertRaises(RuntimeError), b.comparisons(["example"]):
            self.assertEqual(b.tests.MODELS, ["example"])
            raise RuntimeError()
        self.assertEqual(b.tests.MODELS, before)


if __name__ == "__main__":
    unittest.main()
