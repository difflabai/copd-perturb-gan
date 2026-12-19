"""Test exact matching, blinding, scoring and family dependence."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd

import expanded_freeze as ef
import expanded_inputs as ei
import expanded_score as es
import expanded_support as support
import expanded_training as et
import family_fit as ff
import gemma_features as gf
import matching_inputs as mi
import matching_pairs as mp
from common import PINS, load, same


class Design(unittest.TestCase):
    def test_prior_and_new_counts(self):
        subjects = ei.families()
        t = load(ei.OUT / "design.csv")
        self.assertEqual(len(subjects), 875)
        self.assertEqual(len(t), 2382)
        fresh = t[t.fresh]
        self.assertEqual(
            (len(fresh), fresh.key.nunique(), fresh.family.nunique()), (1901, 269, 239)
        )
        covered = set(subjects.loc[subjects.fresh, "family"])
        for d in PINS:
            a = ei.data(d)
            old = ff.full(d)
            self.assertTrue(a.fresh.equals(a.family.isin(covered)))
            self.assertFalse(set(a.key) & set(old.key))
            self.assertFalse(set(fresh.family) & set(old.family))
            self.assertTrue(a.fold.equals(ei.folds(d, a)))
            self.assertTrue(
                pd.concat([a, old]).groupby("family").fold.nunique().eq(1).all()
            )

    def test_disjoint(self):
        old = pd.DataFrame(
            {
                "fold": [1],
                "key": ["a"],
                "family": ["A"],
                "inchikey": ["old"],
                "label": [0],
            }
        )
        test = pd.DataFrame(
            {
                "fold": [-1],
                "key": ["b"],
                "family": ["B"],
                "inchikey": ["new"],
                "label": [np.nan],
            }
        )
        mi.disjoint(old, test)
        for field in ("key", "family", "inchikey", "label", "fold"):
            with self.assertRaises(ValueError):
                ef.representations(old, test.assign(**{field: old[field]}), {}, {})

    def test_no_held_measurement_during_prediction(self):
        # The training transform receives no target data from a new family.
        train = pd.DataFrame(
            {
                "key": list("abcde"),
                "pert_dose": 1.0,
                "family": list("ABCDE"),
                "fold": range(5),
                "inchikey": list("abcde"),
                "label": np.arange(5, dtype=float),
                "plates": 2,
                "n": 3,
            }
        )
        query = train.iloc[:1].assign(
            key="f", family="F", inchikey="f", fold=-1, label=np.nan
        )
        rng = np.random.default_rng(19)
        a = {k: rng.normal(size=(5, 6)) for k in gf.NETWORK}
        b = {k: rng.normal(size=(1, 6)) for k in gf.NETWORK}
        x = pd.concat([train, query], ignore_index=True)
        expected = gf.stack(x, {k: np.vstack([a[k], b[k]]) for k in a})
        train[mi.REP] = expected[mi.REP].iloc[:5]
        y = ef.representations(train, query, a, b)
        same(y[mi.REP], expected[mi.REP].tail(1))
        self.assertTrue(y.label.isna().all())
        train[mi.REP[0]] += 0.1
        with self.assertRaises(AssertionError):
            ef.representations(train, query, a, b)

    def test_fixed_triple(self):
        groups = {
            "a": {1: set("ABCD"), 2: set("ABD")},
            "b": {1: set("ABC"), 2: set("ABC")},
            "c": {1: set("ABC"), 2: set("ABC")},
            "d": {1: set("ABCDE"), 2: set("ABCDE")},
            "e": {1: set("DEF"), 2: set("DEF")},
            "f": {1: set("ABC"), 2.0001: set("ABC")},
        }
        family = dict(zip("abcdef", "ABBCDE", strict=True))
        r = SimpleNamespace(low=1, high=2)
        stats, lines = support.count(r, groups, family, set("ABCD"))
        self.assertEqual(list(stats.values()), [4, 4, 3, 2, 1])
        self.assertEqual(lines, "A|B|C")
        stats, lines = support.count(r, groups, family, set("AB"))
        self.assertEqual(stats["fixed_three"], 0)
        self.assertEqual(stats["all_query_lines"], 3)
        self.assertEqual(lines, "")

    def test_join_requires_all_four_rows(self):
        drugs = pd.DataFrame(
            {
                "key": list("aabbccddee"),
                "family": list("AABBCCBBDD"),
                "pert_dose": [1, 2, 1, 2, 1, 2, 1, 2, 1, 2.0001],
            }
        )
        raw = drugs.assign(
            line=[
                list(s)
                for s in [
                    "ABCD",
                    "ABC",
                    "ABC",
                    "ABCD",
                    "ABD",
                    "ABD",
                    "ABC",
                    "ABC",
                    "ABC",
                    "ABC",
                ]
            ],
            plates=2,
        ).explode("line")
        target = pd.Series(
            [1], index=pd.MultiIndex.from_tuples([(1, 2)], names=mp.DOSES)
        )
        pairs = ef.comparisons(drugs, raw, target)
        self.assertEqual(list(pairs.b), ["b", "d"])
        self.assertEqual(set(pairs.a), {"a"})
        self.assertEqual(set(pairs.lines), {"A|B|C"})
        with self.assertRaises(ValueError):
            ef.comparisons(drugs, raw.assign(plates=1), target)
        with self.assertRaises(ValueError):
            ef.comparisons(drugs, pd.concat([raw, raw.head(1)]), target)

    def test_only_old_data_when_requested(self):
        initial = [mi.OUT, mp.OUT, et.mf.OUT, et.ms.SEARCHES]
        with et.expanded():
            self.assertEqual(mi.OUT, et.OUT)
            self.assertEqual(mp.OUT, et.OUT)
            self.assertEqual(et.mf.OUT, et.OUT)
            self.assertEqual(et.ms.SEARCHES, ("rows", "pairs", "fitted"))
        self.assertEqual(initial, [mi.OUT, mp.OUT, et.mf.OUT, et.ms.SEARCHES])

    def test_all_locks_before_any_scoring(self):
        with (
            patch.object(ef, "frozen", side_effect=[None, None, ValueError("lock")]),
            patch.object(es.mx, "measurement") as opened,
        ):
            with self.assertRaisesRegex(ValueError, "lock"):
                es.run()
            opened.assert_not_called()


class Evaluation(unittest.TestCase):
    def test_shared_family_draws(self):
        rows = pd.DataFrame(
            {
                "a": list("aaab"),
                "b": list("bbcd"),
                "family_a": list("AAAB"),
                "family_b": list("BBBA"),
            }
        )
        # Only A-B appears. Equal weight per drug pair excludes counting a-b twice.
        weight = es.by_drug(rows)
        same(weight, [1 / 6, 1 / 6, 1 / 3, 1 / 3])
        y = np.array([[1, 0.5], [1, 0.5], [0, 0.5], [0, 0.5]])
        index = pd.Index(["A", "B"])
        draw = np.array([[0, 2], [1, 1], [2, 0]])
        n, z = es.evaluate(rows, y, weight, index, draw)
        self.assertEqual(n, 1)
        same(z[0], [1 / 3, 0.5])
        same(z[2], z[0])
        self.assertTrue(np.isnan(z[[1, 3]]).all())
        with self.assertRaises(ValueError):
            es.evaluate(rows.assign(family_b="Z"), y, weight, index, draw)
        with self.assertRaises(ValueError):
            es.evaluate(rows.assign(family_b="A"), y, weight, index, draw)

    def test_weighted_resampling_vs_literal(self):
        rng = np.random.default_rng(2)
        x = pd.DataFrame({"family_a": list("ABABD"), "family_b": list("BAECD")})
        x.loc[4, "family_b"] = "C"
        y = rng.random((5, 7))
        w = rng.random(5)
        index, draw = es.sample(x, n=260)
        n, z = es.evaluate(x, y, w, index, draw)
        self.assertEqual(n, 4)
        for j, m in enumerate(draw):
            new = (
                w * m[index.get_indexer(x.family_a)] * m[index.get_indexer(x.family_b)]
            )
            if new.sum():
                same(z[j + 1], np.average(y, axis=0, weights=new))
            else:
                self.assertTrue(np.isnan(z[j + 1]).all())
        same(z[0], np.average(y, axis=0, weights=w))

    def test_missing_growth_not_clear(self):
        x = pd.DataFrame(
            {
                "key": ["a"] * 3,
                "name": ["A"] * 3,
                "pert_dose": [1, 2, 4],
                "family": ["f"] * 3,
                "growth": ["clear", "clear", "unknown"],
                "anchor": [1.0, 1.0, np.nan],
                "split_direct": [True, True, False],
                "split_separate": [False, True, True],
                "every_direct": [False, True, False],
                "every_separate": [False] * 3,
            }
        )
        t = es.flags_by_drug(x)
        self.assertEqual(len(t), 3)
        self.assertFalse(t.distinct.any())
        self.assertEqual(t.growth.eq("unknown").sum(), 2)
        self.assertEqual(t.split_direct.sum(), 1)
        self.assertEqual(t.split_separate.sum(), 1)
        self.assertEqual(t.every_direct.sum(), 0)
        with self.assertRaises(ValueError):
            es.flags_by_drug(x.assign(growth="clear"))

    def test_endpoint_mapping(self):
        g = pd.DataFrame(
            {
                "key": list("aabbcc"),
                "name": list("AABBCC"),
                "family": list("AABBCC"),
                "pert_dose": [1, 2] * 3,
                "first_direct": [0.2, 0.2, 0.7, 0.2, 0.2, 0.3],
                "later_direct": [0.4, 0.3, 0.1, 0.3, 0.1, 0.3],
                "cut_direct": [0.15] * 6,
                "growth": "clear",
                "anchor": [1, 2] * 3,
                "split_direct": [True, True, False, True, False, True],
                "every_direct": False,
                "split_separate": False,
                "every_separate": False,
            }
        )
        lines = g.assign(line=[list("XYZ")] * 6, plates=2).explode("line")
        design = pd.Series(
            [1], index=pd.MultiIndex.from_tuples([(1, 2)], names=mp.DOSES)
        )
        pred = ef.comparisons(g, lines, design)
        with patch.object(mp, "primary", return_value=design):
            p, v = es.observed("copd", pred, g, lines)
            self.assertEqual(len(v), 3)
            self.assertEqual(list(p.minimum), [1, 1, 0])
            self.assertEqual(list(p.sole_hit), [True, True, False])
            self.assertFalse(p.repeatable.any())
            with self.assertRaises(ValueError):
                es.observed("copd", pred.iloc[::-1], g, lines)
            with self.assertRaises(ValueError):
                es.observed("copd", pred, g.assign(split_direct=True), lines)

    def test_exported_counts(self):
        t = load(ei.OUT / "support.csv")
        self.assertEqual(len(t), 162)
        self.assertTrue(t.fixed_three.ge(t.old_fixed_three).all())
        self.assertEqual(t.old_fixed_three.ge(30).sum(), 21)
        self.assertEqual(t.fixed_three.ge(30).sum(), 35)
        self.assertEqual(t.three_shared.ge(30).sum(), 42)
        self.assertEqual(t[t.fixed_three.ge(30) & t.direct_open].shape[0], 20)
        self.assertEqual(t[t.disease.eq("alz")].fixed_three.max(), 3)
