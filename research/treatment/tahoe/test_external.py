"""Check the source separation, exposure logic, new outcomes and missing-slot bounds."""

import itertools
import unittest
from xml.etree import ElementTree

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

from evaluate import limits, passed
from figure import chart
from register import DOSES, HERE, ROOT, read, verify
from score import score


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify()
        verify("frozen.sha256")
        cls.pairs = read("results.csv")
        cls.primary = cls.pairs[cls.pairs.primary == 1]
        cls.samples = read("samples.csv")
        cls.scores = read("scores.csv")
        cls.active = cls.scores[cls.scores.eligible == 1]
        cls.listed = read("eligible.csv")
        cls.planned = read("picks.csv")
        cls.new = cls.primary[cls.primary.lab == "Too little data"]

    def test_sample_units(self):
        x = self.samples
        self.assertFalse(x.duplicated(list(DOSES)).any())
        self.assertEqual(
            (x.drug.nunique(), x.samples.sum(), len(x), x.genes.isna().sum()),
            (379, 1316, 1308, 2),
        )
        self.assertEqual((len(self.scores), len(self.active)), (1306, 1293))
        self.assertTrue(self.active[["treated", "control"]].ge(100).all().all())
        self.assertTrue(self.scores.groupby("plate").control.nunique().eq(1).all())
        self.assertEqual(len(self.listed), 416)
        self.assertEqual(
            (len(self.listed[self.listed.selected == 1]), self.listed.key.nunique()),
            (76, 113),
        )

    def test_parent_and_pair(self):
        self.assertEqual((len(self.pairs), self.primary.key.nunique()), (37, 35))
        raw = read("materials.csv")
        use = raw[raw.use == 1]
        self.assertEqual(len(use), 120)
        self.assertFalse(use.drug.str.contains("%|/").any())
        self.assertTrue((use.deposited.str[:14] == use.parent.str[:14]).all())
        self.assertTrue((self.primary.high <= self.primary.peak).all())
        self.assertTrue((self.primary.high >= 2 * self.primary.low).all())
        self.assertEqual(
            self.primary.covered_again.value_counts().to_dict(), {1: 13, 0: 5}
        )
        for r in self.primary.itertuples():
            x = self.listed
            g = x[(x.key == r.key) & (x.selected == 1)]
            self.assertEqual(set(g.drug), {r.drug})
            self.assertEqual(set(g.dose), {r.high, r.low})
            self.assertEqual(len(g), r.plates)
            self.assertTrue((g.in_range * g.eligible).eq(1).all())

    def test_no_pooling_or_upgrades(self):
        self.assertEqual(
            set(self.new.name),
            {
                "zileuton",
                "ranolazine",
                "voriconazole",
                "esmolol",
                "nevirapine",
                "methotrexate",
            },
        )
        self.assertTrue(self.new[["low_plates", "high_plates"]].eq(1).all().all())
        self.assertTrue(
            self.new[["low_growth", "high_growth"]].eq("unknown").all().all()
        )
        self.assertEqual(self.new.identity.eq("full in both").sum(), 4)
        self.assertEqual(
            self.new[
                [
                    "direct",
                    "separate",
                    "direct_rank",
                    "direct_center",
                    "separate_rank",
                    "separate_center",
                ]
            ]
            .sum()
            .sum(),
            0,
        )
        self.assertEqual(
            (self.new.high_direct_min.gt(0) | self.new.low_direct_min.gt(0)).sum(), 4
        )
        self.assertTrue(
            set(self.new.key).isdisjoint(read("../common_levels/measurements.csv").key)
        )
        self.assertEqual(
            (ROOT / "common_levels/current.csv").read_bytes(),
            (ROOT.parents[1] / "docs/decisions.csv").read_bytes(),
        )

    def test_direction(self):
        a = (
            read("profiles.csv.gz")
            .set_index(list(DOSES))
            .astype(np.float32)
            .astype(float)
        )
        y = (
            read("../repurpose/contrasts.csv.gz")
            .set_index("gene")
            .loc[a.columns]
            .direct
        )
        self.assertEqual(len(a.columns), 965)
        self.assertEqual(y.notna().sum(), 887)
        x = self.scores.set_index(list(DOSES))
        for i in [0, 342, 685, 1019, 1305]:
            v = a.iloc[i]
            keep = v.notna() & y.notna()
            r = x.loc[v.name]
            self.assertAlmostEqual(
                r.direct, -pearsonr(v[keep], y[keep]).statistic, places=12
            )
            self.assertAlmostEqual(
                r.direct_rank, -spearmanr(v[keep], y[keep]).statistic, places=12
            )
        self.assertTrue(np.isnan(passed(pd.Series([1, np.nan]))))
        s, _ = score(
            np.array(
                [
                    [1.0, 2, 3, np.nan, np.nan],
                    [1.0, 1.0, 1.0, 1.0, 1.0],
                    [5, 4, 3, 2, np.nan],
                ]
            ),
            np.arange(5),
        )
        self.assertTrue(np.isnan(s[:2]).all())
        self.assertAlmostEqual(s[2], 1)

    def test_repeatability(self):
        repeats = read("repeats.csv")
        self.assertEqual(
            (len(repeats), repeats.drug.nunique(), repeats.direct_same.sum()),
            (146, 111, 83),
        )
        n = self.active.groupby(["drug", "dose"]).direct.agg(["size", "min", "max"])
        self.assertEqual(((n["size"] > 1) & (n["min"] < 0) & (n["max"] > 0)).sum(), 63)
        self.assertEqual((self.active.direct * self.active.separate).gt(0).sum(), 1260)
        a = read("agreement.csv").query('score=="direct" and baseline=="matched"')
        self.assertEqual(
            list(zip(a.levels, a.correct, strict=True)), [(71, 42), (35, 24), (14, 8)]
        )

    def test_follow_up(self):
        r = self.primary
        self.assertEqual(
            (
                r.direct.sum(),
                r.separate.sum(),
                r.growth_ok.sum(),
                r.repeated.sum(),
                r.follow_up.sum(),
            ),
            (7, 6, 10, 3, 0),
        )
        self.assertEqual((r.direct * r.growth_ok).sum(), 4)
        self.assertEqual((r.direct * r.repeated).sum(), 0)
        self.assertEqual(set(r[r.sensitivity == 1].name), {"pentoxifylline"})
        self.assertEqual(set(r[r.smoking == 1].name), {"hydroxyurea"})
        self.assertTrue(
            read("readings.csv")
            .query('selected==1 and name=="pentoxifylline"')
            .smoking_count.eq(0)
            .all()
        )

    def test_lists(self):
        self.assertTrue(
            self.planned.groupby(["pool", "method"]).key.nunique().eq(10).all()
        )
        self.assertEqual(self.planned.method.nunique(), 34)
        perf = read("methods.csv")
        m = perf[perf.pool == "common"].set_index("method")
        self.assertTrue(m.missing.eq(0).all())
        self.assertEqual(
            m.loc[
                [
                    "Three neighbors",
                    "ParticleGAN",
                    "ParticleGAN repeat",
                    "CellGemma generated",
                ],
                "positive",
            ].tolist(),
            [4, 3, 3, 4],
        )
        old = perf[(perf.pool == "original") & (perf.method == "ParticleGAN")].iloc[0]
        self.assertEqual(
            (old.missing, old.minus_simple_min, old.minus_simple_max), (10, -8, 9)
        )

    def test_bounds(self):
        left = {"common", "a", "b", "x"}
        right = {"common", "c", "d", "e"}
        measured = {"x": 0, "e": 1}
        all_gaps = sorted((left | right) - set(measured))
        differences = []
        for vals in itertools.product([0, 1], repeat=len(all_gaps)):
            hits = measured | dict(zip(all_gaps, vals, strict=True))
            differences.append(sum(hits[k] for k in left) - sum(hits[k] for k in right))
        self.assertEqual(
            limits(left, right, measured), (min(differences), max(differences))
        )

    def test_site(self):
        docs = ROOT.parents[1] / "docs"
        self.assertEqual(
            (HERE / "results.csv").read_bytes(),
            (docs / "second-study.csv").read_bytes(),
        )
        self.assertEqual(chart(), (docs / "six.svg").read_text())
        svg = ElementTree.fromstring(chart())
        self.assertEqual(sum(t.text == "Yes" for t in svg.findall("{*}text")), 4)
        site = (docs / "index.html").read_text()
        self.assertEqual(
            (site.count('data-extra="1"'), site.count('data-second="1"')), (6, 35)
        )
        self.assertIn('id="second-study"', site)


if __name__ == "__main__":
    unittest.main()
