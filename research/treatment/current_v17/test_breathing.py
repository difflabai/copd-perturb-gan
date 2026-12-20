import unittest
import xml.etree.ElementTree as etree
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import breathing_chart as chart
import breathing_data as data
import breathing_predict as predict
import breathing_score as score
import breathing_trial as trial
from balance import synthetic
from control_v21 import read


class BreathingTest(unittest.TestCase):
    def test_decoder_training_only(self):
        s = synthetic(True)
        ids = np.repeat(np.arange(len(s.train)), 64)
        predict.rows(s, ids)
        for j in (len(s.train), 1, -1, len(s.coord)):
            b = ids.copy()
            b[0] = j
            with self.assertRaises(ValueError):
                predict.rows(s, b)

    def test_group_direction(self):
        x = np.array([[1, 5, 3], [3, 5, 1]], float)
        np.testing.assert_array_equal(predict.delta(x), [2, 0, -2])
        with self.assertRaises(ValueError):
            predict.delta(x[:1])

    def test_committed_predictions(self):
        g = predict.lock()
        z = predict.directions(g, g["genes"])
        self.assertEqual(len(z), 20)
        self.assertEqual(len(g["genes"]), 10576)
        for v in z.values():
            self.assertAlmostEqual(v.mean(), 0.0, places=12)
            self.assertAlmostEqual(np.linalg.norm(v), 1.0, places=12)
        with self.assertRaises(ValueError):
            predict.directions(g, [g["genes"][0]] * 2)
        g["alveolar"][0, 0, 0] += 1
        with self.assertRaises(AssertionError):
            predict.verify(g)

    def test_repeated_sample_cannot_change_units(self):
        people = np.arange(104) % 10
        t = pd.DataFrame(
            dict(
                pool=people,
                meta_sample=np.arange(104),
                sex=np.where(people < 5, "F", "M"),
                copd_status="COPD",
                cancer_status="no cancer",
                smoking_status="former",
                smoking_status__homogeneous=True,
                **{k: people + 1 for k in data.CLINICAL},
            )
        )
        _, a = data.included(t)
        _, b = data.included(pd.concat([t, t.iloc[:17]], ignore_index=True))
        pd.testing.assert_frame_equal(a, b)
        self.assertEqual(len(a), 10)
        for k, v in [
            (data.FEV, 120),
            ("sex", "M"),
            ("smoking_status__homogeneous", False),
            ("smoking_status", "never"),
            ("meta_sample", 1),
        ]:
            changed = t.copy()
            changed.loc[0, k] = v
            with self.assertRaises(ValueError):
                data.included(changed)

    def test_different_library_and_sample_weights(self):
        z = np.array([[20, 2, 2], [0, 5, 3], [1, 1, 1]], float)
        libs = np.array([25, 10, 1000])
        b = data.profiles(z, libs, np.array([0, 0, 1]))
        np.testing.assert_allclose(b["pooled"][0], [1.0, 2 / 3, 1 / 3])
        np.testing.assert_allclose(b["equal"][0], [2 / 3, 0.75, 7 / 12])
        np.testing.assert_allclose(b["log"][0], np.log1p(10000 * z[:2].sum(0) / 35))
        np.testing.assert_allclose(b["pooled"][1], 2 / 3)
        with self.assertRaises(ValueError):
            data.profiles(z, libs * 0, np.array([0, 0, 1]))

    def test_permutations_and_sign(self):
        y = np.arange(10)
        sex = np.array(["M", "F"] * 5)
        x = np.stack([y, -y, y % 3]).T
        both = score.spearman(x, y, sex)
        for i, n in enumerate(score.SEXES):
            for j in range(x.shape[1]):
                self.assertAlmostEqual(
                    both[i, j], spearmanr(x[sex == n, j], y[sex == n]).statistic
                )
        v = score.permutations_by_sex(x, y, sex)
        np.testing.assert_allclose(v[0], both.mean(0), atol=1.0e-11)
        np.testing.assert_allclose(v.mean(0), 0, atol=1.0e-11)
        self.assertEqual(v.shape, (14400, 3))
        self.assertEqual((v[:, 0] >= 1 - score.EPS).sum(), 1)
        self.assertEqual((v[:, 0] >= 0.75 - score.EPS).sum(), 242)
        with self.assertRaises(ValueError):
            score.ranks(np.ones(4))

    def test_wrong_pool_count(self):
        with self.assertRaises(ValueError):
            score.permutations_by_sex(
                np.ones((8, 2)), np.arange(8), np.array(["F", "M"] * 4)
            )

    def test_score_summary(self):
        proj = read(predict.ROOT / "correlations.csv")
        ls = read(predict.ROOT / "advantages.csv")
        plan = score.decision(proj, ls)
        pd.testing.assert_frame_equal(
            plan, read(predict.ROOT / "decisions.csv"), check_exact=True
        )
        self.assertEqual(plan.signal.tolist(), [True, False, False])
        self.assertFalse(plan.prefer_model.any())
        self.assertEqual(len(proj), 60)
        self.assertEqual(len(ls), 24)
        with self.assertRaises(ValueError):
            score.decision(proj, ls.iloc[1:])
        self.assertTrue(read(predict.ROOT / "sorted.csv").auc.eq(1).all())

    def test_drug_response_orientation_and_uncertainty(self):
        w = np.array([1.0, -1.0])
        x = pd.DataFrame([[1, 2, 3], [3, 2, 1]], columns=list("abc"))
        y = -np.array([-1, 0, 1]) / np.sqrt(2)
        fit = SimpleNamespace(
            data=x, draws=(w, w[None, :], np.tile(w, (5000, 1)), None)
        )
        z, a, b = trial.contrast(fit, list("abc"), {"one": y, "two": -y})
        np.testing.assert_allclose(z, [1, -1])
        np.testing.assert_allclose(a[:, 0], 1.0)
        np.testing.assert_allclose(b[:, 1], -1.0)
        fit.draws = (w, w[None, :], a[:4999], None)
        with self.assertRaises(ValueError):
            trial.contrast(fit, list("abc"), {"one": y})

    def test_one_real_result_cannot_cover_a_missing_drug(self):
        t = read(predict.ROOT / "inhalers.csv")
        d = read(predict.ROOT / "decisions.csv")
        pd.testing.assert_frame_equal(
            trial.combined(t, d), read(predict.ROOT / "answer.csv"), check_exact=True
        )
        self.assertFalse(trial.combined(t, d).retain_signal_for_drug_test.any())
        with self.assertRaises(ValueError):
            trial.combined(t.iloc[:-1], d)
        changed = t.copy()
        changed.loc[0, "genes"] -= 1
        with self.assertRaises(ValueError):
            trial.combined(changed, d)
        changed = t.copy()
        changed.loc[0, "lower"] = 0.0
        self.assertFalse(trial.combined(changed, d).retain_signal_for_drug_test.any())

    def test_chart(self):
        self.assertEqual(chart.rows()[0], ("Air sacs", 0.75, 0.75, "Unclear", "Yes"))
        self.assertEqual(chart.rows()[-1][3:], ("Yes", "Yes"))
        self.assertEqual(chart.svg(), chart.OUT.read_text())
        self.assertIn("ten pools", etree.fromstring(chart.svg())[1].text)


if __name__ == "__main__":
    unittest.main()
