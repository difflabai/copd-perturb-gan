"""Regression tests for the corrected laboratory comparison. No GPU or raw data."""

import json
import unittest

import pandas as pd
import numpy as np

import comparable_cells as c
import comparable_data as d
import comparable_freeze as f
import comparable_outcomes as o
import comparable_targets as tg
import comparable_score as s
import comparable_search as g
import correct_freeze as cf
import correct_source as fix
from correct_score import metrics, RESULT
from comparable_data import OUT, read


class Layout(unittest.TestCase):
    def test_unique_cell(self):
        x = ["SIDM007", "SIDM008", "SIDM009", "SIDM007"]
        a = c.allocation(x)
        self.assertEqual(list(a.half), ["A", "B", "A"])
        pd.testing.assert_frame_equal(a, c.allocation(x[::-1]))
        t = pd.DataFrame({c.ID: x[:3], "SCAN_ID": [1, 2, 3], "series": [1, 1, 2]})
        self.assertEqual(len(c.attach(t, a)), 3)
        with self.assertRaises(ValueError):
            c.attach(t.assign(SCAN_ID=1, series=1), a)

    def test_count_sanger_models_once(self):
        q = read(OUT / c.DIR / "coverage.csv")
        self.assertEqual(len(q), 4)
        self.assertEqual(q.shared_cells.sum() + q.shared_scans.sum(), 0)
        self.assertTrue(read(OUT / c.DIR / "lines.csv")[c.ID].is_unique)
        self.assertEqual(c.cases().groupby("series").size().to_dict(), {1: 355, 2: 184})

    def test_families_and_labels(self):
        for panel in fix.PREVIOUS + fix.CHANGED:
            a, b = fix.source(panel, 100)
            self.assertTrue(set(a.family).isdisjoint(b.family))
            self.assertTrue(a.warning.eq(a.ptc.lt(80)).all())
            self.assertTrue(b.warning.isna().all())
            self.assertTrue(a.groupby("family").cv.nunique().eq(1).all())
            self.assertEqual(len(b), 1505)
            if panel in c.HALF:
                self.assertEqual(a.source.str.startswith("GDSC2").sum(), 134)

    def test_controls(self):
        df = pd.DataFrame(
            dict(
                identity=["exact", "parent", "exact", "exact", "exact", "exact"],
                n=[100, 101, 100, 100, 99, 101],
                series=[2, 2, 1, 2, 1, 1],
                control=["NC-1", "NC-1", "NC-1", "NC-0", "NC-0", "NC-0"],
            )
        )
        self.assertEqual(tg.control(df).index.tolist(), [0, 5])

    def test_select_without_outcome(self):
        q = pd.DataFrame(
            {
                "disease": ["a", "b", "c", "d"],
                "key": ["x", "y", "z", "a"],
                "low": [1, 1, 1, 2],
                "high": [4, 2, 8, 4],
            }
        )
        r = pd.DataFrame(
            {
                "key": ["x", "x", "x", "y", "z", "z"],
                "source": ["t", "t", "t", "t", "t", "s"],
                "level": [0.5, 2, 5, 2, 1, 8],
            }
        )
        u = tg.nearest(q, r)
        self.assertEqual(len(u), 5)
        self.assertEqual(u.loc[u.matched, "low_test"].tolist(), [0.5])
        self.assertEqual(u.loc[u.matched, "high_test"].tolist(), [5])
        self.assertTrue(u[u.key.eq("a")].low_test.isna().all())
        with self.assertRaises(ValueError):
            tg.nearest(q, r.assign(ptc=101))

    def test_historical_join(self):
        q = read(OUT / o.RESULT / "by_question.csv")
        self.assertEqual(len(q), 162)
        self.assertEqual(q.ptc_pair.sum(), 19)
        self.assertEqual(q.rechecked.sum(), 9)
        self.assertFalse(q[q.review].rechecked.any())
        self.assertFalse(q[q.disease.eq("alz")].line_pair.any())
        self.assertFalse(q.duplicated(["key", "disease"]).any())

    def test_warning_boundary(self):
        a = o.prep(pd.DataFrame({"ptc": [80.0, 79.99, np.nan]}))
        self.assertEqual(a.outcome.tolist(), ["fail", "pass", "unknown"])
        self.assertTrue(np.isnan(a.warning.iloc[-1]))
        with self.assertRaises(ValueError):
            o.label(pd.Series([np.inf]))

    def test_splits_agreement(self):
        a, b = map(o.halves, c.HALF)
        x = o.agreed(a, b).set_index("test")
        self.assertEqual(int(x["unknown"].sum()), 0)
        np.testing.assert_allclose(x.loc[d.SECOND, "agreement"], 183 / 184)
        np.testing.assert_allclose(x.loc[d.OTHER, "agreement"], 351 / 355)
        np.testing.assert_allclose(x.loc[d.SECOND, "positive"], 32 / 33)


class Generator(unittest.TestCase):
    def test_stable_distinct_picks(self):
        z = pd.DataFrame(
            dict(
                key=list("baaa"),
                prism_level=[1, 3, 1, 1],
                level=[1, 1, 1, 1],
                source=list("tqba"),
            )
        )
        self.assertEqual(f.ranks(z, [1, 1, 1, 1]).tolist(), [[3, 0]])
        self.assertEqual(f.ranks(z, [0.1, 0.5, 0.2, 0.3]).tolist(), [[1, 0]])
        with self.assertRaises(ValueError):
            f.ranks(z, [1, 1, 1, np.nan])

    def test_learnt_and_null(self):
        j = json.loads((OUT / g.CONTROL / "decision.json").read_text())
        self.assertTrue(j["ok"])
        self.assertEqual(len(j["runs"]), 4)
        for row in j["runs"]:
            self.assertTrue(row["passed"])
            if row["task"] == "known":
                self.assertLess(row["error"], row["uniform_error"])
            else:
                self.assertLess(abs(row["correlation"]), 0.1)

    def test_mask(self):
        rng = np.random.default_rng(7)
        x = rng.uniform(0, 1, (40, 16))
        points = rng.uniform(-1, 1, (24, 16))
        y = np.arange(40) % 2
        w = rng.uniform(0.1, 1, 40)
        for form in g.FORMS:
            b, theta = g.mapping(x, y, w, form, 2, points, mask=True)
            self.assertFalse(theta[:, 14:].any())
            if form == "original":
                np.testing.assert_allclose(theta.sum(axis=1), 1)
            else:
                np.testing.assert_allclose(
                    np.average(x @ theta.T + b, weights=w, axis=0),
                    np.average(y, weights=w),
                )
        with self.assertRaises(ValueError):
            g.mapping(x, y, w, "original", 1, points * 20)

    def test_not_coding_sanger_like_ctrp(self):
        t, n = fix.ci.setup("matched")
        x, _ = fix.ci.features(t, "matched")
        s = t.source.str.startswith("GDSC")
        self.assertTrue(x.Sanger.eq(s.astype(int)).all())
        self.assertTrue(x.loc[s, ["legacy", "next"]].eq(0).all().all())
        self.assertTrue(x[fix.EXTRA[1:]].sum(axis=1).eq(x.Sanger).all())
        a = read(OUT / fix.ROOT / "audit.csv")
        self.assertFalse(a[a.panel.isin(fix.PREVIOUS)].changed.any())
        self.assertTrue(a[a.panel.isin(fix.CHANGED)].changed.gt(0).all())
        z = fix.component("matched", 100)
        pd.testing.assert_frame_equal(
            z,
            read(OUT / fix.tool("matched") / "third_100.csv.gz"),
            check_exact=False,
            rtol=0,
            atol=1e-12,
        )
        self.assertGreater((z.corrected - z[fix.OLD]).abs().max(), 0.1)

    def test_search_records(self):
        cf.frozen()
        for root, n in [(o.PRED, 60), (OUT / cf.PRED, 28)]:
            t = read(root / "runs.csv")
            self.assertEqual(len(t), n)
            self.assertTrue(t.status.eq("completed").all())
            self.assertTrue(t.steps.eq(1200).all())
            self.assertFalse(t.duplicated(["form", "seed", "percent", "panel"]).any())
            self.assertTrue(set(t.seed) == set(g.SEEDS))


class Measurement(unittest.TestCase):
    def test_one_vote_per_drug(self):
        q = pd.DataFrame(
            dict(
                key=list("aabc"),
                prism_level=[1, 2, 1, 1],
                level=[1, 2, 1, 1],
                source="lab",
                family=list("ffaa"),
                warning=[0.0, 0.0, 1.0, np.nan],
                within=[True] * 4,
                p=[0.0, 0.0, 0.25, 0.75],
            )
        )
        z, ix, e = s.unit(q, ["p"])
        self.assertEqual(z.unknown.iloc[0], 1)
        self.assertEqual(z.hits.iloc[0], 1)
        self.assertEqual(z.top.iloc[0], 3)
        self.assertEqual(z.brier.iloc[0], 0.75**2 / 2)
        self.assertEqual(len(e), 2)
        self.assertEqual(z.observed_rate.iloc[0], 0.5)

    def test_common_family_draws(self):
        x = s.sampling(("a", "a", "b", "c"))
        self.assertEqual(x.shape, (10000, 4))
        np.testing.assert_array_equal(x[:, 0], x[:, 1])
        np.testing.assert_array_equal(x[:, 1:].sum(axis=1), 3)
        self.assertGreater(x[:, 2].std(), 0.4)

    def test_keep_common_drugs(self):
        a = pd.DataFrame({"p": [0.1, 0.3, 0.2]}, index=["a", "b", "c"])
        b = pd.DataFrame({"p": [0.9, 0.5]}, index=["a", "b"])
        h = s.combine_split(a, b)
        self.assertEqual(h.index.tolist(), ["a", "b"])
        np.testing.assert_allclose(h.p, [0.5, 0.4])

    def test_scores_match_picks(self):
        t = metrics(RESULT, "scores")
        p = metrics(RESULT, "picks")
        keys = [*s.SUMMARY, "panel", "method"]
        z = p.groupby(keys)
        self.assertTrue(z.key.nunique().eq(10).all())
        self.assertTrue(p[p.scope.eq("within")].within.all())
        h = t[t.percent.eq(100)].set_index(keys)
        pd.testing.assert_series_equal(
            z.warning.sum().astype(float).sort_index(),
            h.hits.astype(float).sort_index(),
            check_names=False,
        )
        self.assertTrue(t[~t.method.isin(f.RAW)].brier.between(0, 1).all())

    def test_round_labels(self):
        for k in d.GROUPS:
            for side in [None] if k == d.FIRST else [None, *c.HALF]:
                a = f.place(k, side)
                b = cf.corrected_place(k, side)
                self.assertNotEqual(a, b)
                self.assertEqual(
                    (a / "outcomes.csv").read_bytes(), (b / "outcomes.csv").read_bytes()
                )
                obs = set(read(b / "outcomes.csv").id)
                for ids in json.loads((b / "picks.json").read_text()).values():
                    self.assertEqual(len(set(ids)), 10)
                    self.assertFalse(set(ids) - obs)


if __name__ == "__main__":
    unittest.main()
