"""Hard checks on claims in the matching report."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

import matching_examples as mx
import matching_freeze as mf
import matching_inputs as mi
import matching_score as sc
import matching_search as ms
from common import PINS, load, same
from matching_inputs import OUT


class Comparisons(unittest.TestCase):
    def test_forecasts(self):
        for d in PINS:
            records = mf.archived(d)
            self.assertEqual(len(records), 8)
            x = mf.frozen(d)
            q = load(OUT / d / "selected.csv").set_index("method")
            for stage in ms.SEARCHES:
                for seed in ms.pm.SEEDS:
                    record = records[d, stage, seed]
                    label = mf.name(stage, ms.GAN, seed)
                    self.assertEqual(record["release"], "0.19.0")
                    if record["status"] != "completed":
                        self.assertNotIn(label, x)
                        continue
                    self.assertEqual(
                        [r["step"] for r in record["steps"]], list(ms.pm.STEPS)
                    )
                    self.assertTrue(x[label].notna().all())
                    bypass = q.loc[mf.name(stage, ms.BYPASS, seed)]
                    same(q.loc[label, mi.gf.REFS], bypass[mi.gf.REFS])
                    same(np.zeros(3), bypass[mi.REP])

    def test_missing_fit(self):
        change = {"other": np.array([0.51, 0.49, 0.55])}
        self.assertFalse(sc.comparison(change, "missing", "other")["passes"])
        self.assertFalse(sc.comparison(change, "other", "missing")["passes"])

    def test_both_runs_and_limits(self):
        one = pd.DataFrame(
            [
                {
                    "disease": "x",
                    "rule": "highest",
                    "group": "all",
                    "weight": "drugs",
                    "search": "rows",
                    "seed": seed,
                    "question": question,
                    "reference": ref,
                    "passes": True,
                    "families": 30,
                    "comparisons": 100,
                }
                for seed in ms.pm.SEEDS
                for question, ref in sc.tests("rows", seed)
            ]
        )
        self.assertTrue(sc.decisions(one).credit.item())
        self.assertFalse(sc.decisions(one[one.seed.eq(22)]).credit.item())
        self.assertFalse(sc.decisions(one.assign(families=29)).credit.item())
        one.loc[one.reference.eq("chance") & one.seed.eq(251), "passes"] = False
        self.assertFalse(sc.decisions(one).credit.item())
        self.assertFalse(
            sc.comparison({"m": np.array([0.61, 0.39, 0.75])}, "m", "chance")["passes"]
        )
        self.assertFalse(
            sc.comparison(
                {"m": np.array([0.54, 0.52, 0.55]), "Mean": 0.50}, "m", "Mean"
            )["passes"]
        )

    def test_grouping(self):
        allrows = load(OUT / "scores.csv.gz")
        same_set = sc.headline(allrows).reset_index(drop=True)
        self.assertTrue(same_set.equals(load(OUT / "primary.csv")))
        self.assertEqual(set(allrows.group), {*sc.hc.SLICES, sc.SUPPORTED})
        self.assertEqual(set(allrows.weight), {"drugs", "families"})
        self.assertEqual(set(allrows.rule), {"highest", "most lines"})
        summary = load(OUT / "counts.csv")
        observed = summary[summary.rule.eq("highest") & summary.group.eq("all")]
        self.assertEqual(observed.pairs.sum(), 5156)
        self.assertEqual(observed.sole_hits.sum(), 27)
        self.assertEqual(observed.unique_hits.sum(), 1)
        self.assertFalse(sc.headline(load(OUT / "decisions.csv")).credit.any())

    def test_direct_count(self):
        scores = load(OUT / "primary.csv")
        for d in PINS:
            q = load(mi.hr.OUT / d / "pairs.csv")
            pred = load(OUT / d / "predictions.csv.gz")
            mask = q.rule.eq("highest") & q.minimum_order.ne(0)
            m = scores[scores.disease.eq(d)].set_index("method")
            before = load(ms.pm.ROOT / d / "pairs.csv")
            for seed in ms.pm.SEEDS:
                name = mf.name("fitted", ms.GAN, seed)
                v = np.sign(pred[name][mask]) == q.minimum_order[mask]
                self.assertEqual(v.sum(), m.loc[name, "correct_drug_pairs"])
                same(v.mean(), m.loc[name, "accuracy"])
                self.assertEqual(
                    v[q.sole_hit[mask]].sum(), m.loc[name, "picked_single"]
                )
                previous = (
                    np.sign(before[f"v21-linear {seed}"][mask]) == q.minimum_order[mask]
                )
                same(previous.mean(), m.loc[mf.name("prior", ms.GAN, seed), "accuracy"])

    def test_detect_changes(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.csv.gz"
            v = pd.DataFrame({"x": [1.0, 2.0]})
            mi.compressed(path, v, False)
            mi.compressed(path, v, True)
            with self.assertRaises(ValueError):
                mi.compressed(path, v + 1, True)

    def test_missing_is_not_clear(self):
        a = pd.DataFrame(
            {
                "key": ["x"] * 3,
                "name": ["n"] * 3,
                "family": ["f"] * 3,
                "pert_dose": [1, 2, 4],
                "growth": ["unknown", "clear", "warning"],
                "anchor": [np.nan, 1, 2],
                "split_direct": [True, True, True],
                "every_direct": [False, True, True],
            }
        )
        pairs = mx.amounts(a, "direct")
        self.assertEqual(pairs.growth.tolist(), ["unknown", "warning", "warning"])
        self.assertEqual(pairs.every.sum(), 1)
        self.assertEqual(pairs.split.sum(), 3)
        self.assertFalse(pairs.distinct.any())
        other = mx.amounts(a.assign(growth="clear", anchor=[1, 1, 4]), "direct")
        self.assertEqual(other.distinct.sum(), 2)

    def test_development_examples(self):
        e = load(OUT / "examples.csv")
        initial = e[e.test.eq("split") & e.view.eq("direct") & e.panel.eq("examples")]
        self.assertEqual(
            initial.set_index("disease").positive_drugs.to_dict(),
            {"copd": 3, "osteo": 2, "alz": 0},
        )
        same(initial.positive_drugs, initial.all_warnings)
        strict = e[e.test.eq("every") & e.panel.eq("all")]
        self.assertEqual(strict.clear.sum(), 0)
        single = load(OUT / "signals.csv")
        self.assertTrue(single.high.ge(2 * single.low).all())
        self.assertFalse(
            single.duplicated(["disease", "view", "key", "low", "high"]).any()
        )
        self.assertTrue(single.loc[single.every, "growth"].eq("warning").all())


if __name__ == "__main__":
    unittest.main()
