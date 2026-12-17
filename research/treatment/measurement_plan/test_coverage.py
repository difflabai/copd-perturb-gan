"""Check exact amounts, held families, replayed choices and sparse references."""

import json
import unittest
from itertools import combinations

import numpy as np
from scipy.stats import spearmanr

from common import HERE, KEYS, MODELS, PINS, REPO, load
from coverage_check import advance, corr, locked
from coverage_inputs import CELLS, FIXED, OUT, PANEL, UNRESOLVED, choose
from coverage_scores import MAIN, OUTCOME, PENDING, collapse


class Coverage(unittest.TestCase):
    def test_frozen_order(self):
        refs = {
            0.2: set("abc"),
            0.4: set("abc"),
            0.8: set("de"),
            2: set("abc"),
            6: set("abcd"),
            12: set("abc"),
        }
        self.assertEqual(choose(refs, 6)["high"], 0.4)
        self.assertEqual(choose(refs, 3, {0.2, 0.8, 2})["high"], 2)
        self.assertEqual(choose(refs, 3, {0.2, 0.8, 2})["low"], 0.2)
        self.assertIsNone(choose(refs, 0.3))
        self.assertIsNone(choose(refs, np.nan))
        self.assertIsNone(choose({1: {"x"}, 3: {"y"}}, 4))
        self.assertIsNone(choose({1: {"x"}, 1.999: {"x"}}, 2))
        self.assertEqual(choose({1: {"x"}, 2: {"x"}, 11: {"x"}}, 12)["high"], 2)
        self.assertEqual(
            choose({0.1: {"x", "y"}, 0.7: {"x"}, 2: {"x", "y"}}, 2)["n"], 2
        )

    def test_no_new_truth_or_donors(self):
        design = load(OUT / "design.csv")
        t = load(OUT / "reference_samples.csv")
        self.assertEqual(t.sample_id.nunique(), 604)
        self.assertFalse(t.duplicated(["disease", "panel", "sample_id"]).any())
        self.assertEqual(len(design), 62)
        self.assertEqual(design[design.panel.eq(UNRESOLVED)].key.nunique(), 13)
        for d in PINS:
            f = load(HERE / d / "response/features.csv")
            p = design[design.disease.eq(d)]
            self.assertFalse(
                set(f.loc[f.panel.eq("development"), "family"]) & set(p.family)
            )
            r = t[t.disease.eq(d)]
            self.assertNotIn(CELLS[d], set(r.line))
            if d == "alz":
                self.assertNotIn("NEU", set(r.line))
            for row in p.itertuples():
                s = r[r.panel.eq(row.panel) & r.key.eq(row.key)]
                self.assertEqual(set(s.line), set(row.lines.split("|")))
                self.assertEqual(set(s.pert_dose), {row.low, row.high})
                self.assertLessEqual(2 * row.low, row.high)
                self.assertGreaterEqual(
                    s.groupby(["line", "pert_dose"]).rna_plate.nunique().min(), 2
                )
                self.assertEqual(s.groupby(["line", "pert_dose"]).ngroups, 2 * row.n)
                if row.panel != FIXED:
                    self.assertLessEqual(row.high, min(row.free_peak, 10))
                if row.panel == PANEL:
                    self.assertGreaterEqual(
                        min(row.available_low, row.available_high), 2
                    )
                    self.assertNotIn(row.key, set(f[f.panel.eq(MAIN)].key))

    def test_collapse_recomputes_endpoints(self):
        # axes are line, amount, then direct and generated first / rest
        a = np.array(
            [[[4, 3, 5, 6], [1, 7, 8, 9]], [[3, 10, 9, 0], [12, 11, 2, 1]]], float
        )
        got = collapse(a)
        np.testing.assert_allclose(
            got, [2, 2, 3, 1, 2, 6.5, 1, 2.5, 2.5, 5, 0, 3.5, 3, 0.5, 3, 6]
        )
        expected = np.vstack([collapse(a[:1]), collapse(a[1:])])
        np.testing.assert_allclose(collapse(a[:, None]), expected)
        with self.assertRaises(ValueError):
            collapse(a[:, :1])

    def test_rank_ties(self):
        x = np.array([[2, 0, 3], [2, 1, 3], [5, 2, 3], [3, 0, 3]], float)
        y = np.array([1, 3, 4, 3])
        rho = corr(x, y)
        self.assertTrue(np.isnan(rho[-1]))
        for i in [0, 1]:
            self.assertAlmostEqual(rho[i], spearmanr(x[:, i], y).statistic)

    def test_frozen_scores_and_outcome_counts(self):
        for d, counts in {
            "alz": (10, 68, 0),
            "osteo": (122, 26, 1),
            "copd": (123, 68, 0),
        }.items():
            ranks = locked(d)
            x = ranks[ranks.comparison.eq(OUTCOME)]
            pending = ranks[ranks.comparison.eq(PENDING)]
            out = load(OUT / d / "observed.csv")
            o = out[out.comparison.eq(OUTCOME)]
            self.assertEqual((len(x), len(pending), o.pass_direct.sum()), counts)
            self.assertEqual(set(x.key), set(o.key))
            self.assertFalse(set(pending.key) & set(x.key))
            self.assertFalse(o.both.any())
            self.assertFalse(o[o.panel.eq(PANEL)].pass_direct.any())
            self.assertEqual(o.within.sum(), len(o))
            for frame in (x, pending):
                self.assertTrue(frame.key.is_unique)
                for m in MODELS:
                    self.assertEqual(
                        set(frame["Rank " + m]), set(range(1, len(frame) + 1))
                    )
            results = load(OUT / d / "scores.csv")
            e = results[results.panel.eq(OUTCOME)]
            for m in MODELS:
                self.assertAlmostEqual(
                    e.set_index("method").loc[m, "rho"],
                    spearmanr(o[m], o.minimum).statistic,
                )
            self.assertFalse(advance(e)["advance"])
            self.assertFalse(load(OUT / d / "sensitivity.csv").meets.any())

    def test_neural_agreement_by_pair(self):
        path = OUT / "alz"
        raw = load(path / "cegs_labels.csv")
        pairs = load(path / "cegs_order.csv")
        for r in pairs.itertuples():
            a = raw[raw.key.eq(r.a)].set_index("label")
            b = raw[raw.key.eq(r.b)].set_index("label")
            self.assertNotEqual(a.family.iloc[0], b.family.iloc[0])
            both = sorted(set(a.index) & set(b.index))
            sign = [np.sign(a.at[k, r.measure] - b.at[k, r.measure]) for k in both]
            votes = [s == t for s, t in combinations(sign, 2) if s * t != 0]
            self.assertEqual(
                (sum(votes), len(votes), all(votes)),
                (r.agree_pairs, r.total_pairs, r.unanimous),
            )
        self.assertEqual(
            pairs.groupby("measure").unanimous.sum().to_dict(),
            {"raw": 39, "adjusted": 45},
        )

    def test_spreadsheet_and_browser(self):
        site = REPO / "docs/comparisons"
        entries = load(site / "additional-gaps.csv")
        table = (site / "index.html").read_text()
        rows = json.loads(table.split('id="records">')[1].split("</script>", 1)[0])
        for name, x in (
            ("extension", entries),
            ("excluded", entries[~entries.direct_open]),
            ("untested", entries[entries.direct_open]),
            ("withgrowth", entries[entries.direct_open & entries.under_peak]),
        ):
            keys = {(r["disease"], r["key"]) for r in rows if name in r["tags"]}
            self.assertEqual(set(map(tuple, x[KEYS].to_numpy())), keys)
        self.assertEqual(len(entries), 24)
        self.assertEqual(entries.direct_open.sum(), 11)
        b = entries[entries.name.eq("bortezomib")]
        self.assertTrue(b.filter(regex="^Rank ").eq(1).all().all())
        self.assertTrue(b.warning.all() and b.all_miss.all())
        earlier = load(site / "reuse.csv")
        old = set(map(tuple, earlier[earlier.already_missed][KEYS].to_numpy()))
        self.assertTrue(
            set(map(tuple, entries[~entries.direct_open][KEYS].to_numpy())) <= old
        )
        self.assertEqual(len(load(site / "expanded-results.csv")), 255)
        self.assertEqual(len(load(site / "expanded-ranks.csv")), 162)


if __name__ == "__main__":
    unittest.main()
