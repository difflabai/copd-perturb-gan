"""Checks independent of the planner, including exact-level access and signed effects."""

import json
import unittest
from itertools import product

from budget_page import SOURCES, calculator, checked_repeat, repeat_sheet, selected
from common import HERE, load
from repeat_budget import OUT, evidence


class Reconsider(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {
            k: load(OUT / (k + ".csv"))
            for k in (
                "questions",
                "bounds",
                "decisions",
                "coverage",
                "effects",
                "plans",
            )
        }
        cls.initial = {k: load(HERE / "budget" / (k + ".csv")) for k in SOURCES}
        cls.tests = checked_repeat(cls.data, selected(cls.initial))
        cls.app = json.loads(calculator(cls.data, cls.tests))

    def test_exact_levels(self):
        # Two singles at different amounts never count as a repeat.
        self.assertFalse(evidence(1, 0) or evidence(1, 0))
        self.assertTrue(evidence(2, 0))
        self.assertFalse(evidence(2, 1))
        for args in ((-1, 0), (1, 2), (3, -1), (1.5, 1)):
            with self.assertRaises(ValueError):
                evidence(*args)
        q = self.data["questions"]
        self.assertEqual((q.low_plates.sum(), q.high_plates.sum()), (42, 68))
        self.assertEqual(q[["low_hits", "high_hits"]].sum().sum(), 0)
        self.assertEqual(q.originally_open.sum(), 114)
        self.assertEqual(q.retest.sum(), 30)
        self.assertEqual(q.keep_miss.sum(), 18)
        self.assertTrue(q.keep_miss.eq((q.low_plates > 1) | (q.high_plates > 1)).all())
        self.assertEqual(
            q[q.keep_miss & q.affects.gt(0)].groupby("disease").size().to_dict(),
            {"copd": 4, "osteo": 8},
        )

    def test_calc_stages(self):
        expected = {
            "copd": ([0, 4, 11, 18, 21], [1, 3, 9, 19, 28], [15, 12, 6, 1, 0]),
            "osteo": ([0, 4, 7, 11, 13], [2, 3, 5, 20, 28], [11, 7, 5, 1, 0]),
            "alz": ([0, 11, 37, 37, 46], [0, 0, 8, 8, 28], [20, 13, 1, 1, 0]),
        }
        for d, (totals, exact, max_width) in expected.items():
            t = self.app[d]["tests"]
            rows = self.app[d]["results"]
            for i in range(5):
                done = {j for j, entry in enumerate(t) if entry["stage"] <= i}
                widths = [len(set(r["plus"] + r["minus"]) - done) for r in rows]
                self.assertEqual(
                    (len(done), widths.count(0), max(widths)),
                    (totals[i], exact[i], max_width[i]),
                )
            for item in t:
                self.assertEqual(
                    item["retest"], bool(item["pastLow"] or item["pastHigh"])
                )
                if item["retest"]:
                    self.assertTrue(item["stage"] >= 3)
                    self.assertEqual(item["pastHigh"], 1)
                    self.assertLessEqual(item["pastLow"], 1)

    def test_enumerate_overturned_results(self):
        # Directly enumerate what each subset of the single misses can do to
        # the original lists. This check uses no stored signs or solver code.
        q = self.tests[self.tests.retest]
        p = self.initial["picks"]
        changed = 0
        for d, g in self.data["bounds"].groupby("disease"):
            keys = q[q.disease.eq(d)].key.tolist()
            for r in g.itertuples():
                lists = p[p.disease.eq(d) & p.version.eq(r.version)]
                a = set(lists[lists.method.eq(r.method)].key)
                b = set(lists[lists.method.eq(r.reference)].key)

                def diff(bits, keys=keys, a=a, b=b):
                    hits = {k for k, x in zip(keys, bits, strict=True) if x}
                    return len(hits & a) - len(hits & b)

                deltas = {diff(bits) for bits in product([0, 1], repeat=len(keys))}
                self.assertEqual(deltas, set(range(r.extra_down, r.extra_up + 1)))
                self.assertEqual(max(map(abs, deltas)), r.largest_shift)
                self.assertEqual(r.could_change, len(deltas) - 1)
                changed += len(deltas) > 1
        self.assertEqual(changed, 42)

    def test_original_picks_and_effects(self):
        for d, app in self.app.items():
            p = self.initial["picks"]
            p = p[p.disease.eq(d)]
            for i, t in enumerate(app["tests"]):
                h = p[p.key.eq(t["key"])]
                self.assertTrue(
                    h.low.eq(float(t["low"])).all()
                    and h.high.eq(float(t["high"])).all()
                )
                self.assertTrue(h.open.eq(not t["retest"]).all())
                appeared = set(zip(h.version, h.method))
                influence = 0
                for row in app["results"]:
                    plus = (row["version"], row["method"]) in appeared
                    minus = (row["version"], row["against"]) in appeared
                    self.assertEqual(i in row["plus"], plus and not minus)
                    self.assertEqual(i in row["minus"], minus and not plus)
                    influence += plus != minus
                self.assertEqual(influence, t["affects"])

    def test_group_additions(self):
        t = self.tests
        added = t[t.batch.str.startswith("3")]
        self.assertEqual(
            set(added[~added.retest].name), {"nevirapine", "dabigatran etexilate"}
        )
        self.assertEqual(int(added.retest.sum()), 9)
        fresh = t[t.retest]
        self.assertEqual(fresh[fresh.under_peak].name.tolist(), ["famciclovir"])
        self.assertEqual(fresh.influence.sum(), 81)
        self.assertEqual(fresh.name.nunique(), 12)
        self.assertEqual(fresh.influence.max(), 14)
        self.assertEqual(fresh[fresh.influence.eq(14)].name.tolist(), ["lacosamide"])
        sheet = repeat_sheet(t)
        self.assertEqual(sheet["Old readings at lower amount"].sum(), 9)
        self.assertEqual(sheet["Old readings at higher amount"].sum(), 12)
        self.assertEqual(
            sheet["Test type"].value_counts().sort_values().tolist(), [12, 68]
        )
        self.assertTrue(sheet["Readings for a pass"].eq(4).all())

    def test_unchanged_ceilings(self):
        t = self.data["decisions"]
        self.assertTrue(t[t.require_growth].best_common_gain.eq(0).all())
        x = t.pivot(
            index=["disease", "comparators", "require_growth"],
            columns="rule",
            values="best_common_gain",
        )
        baseline = x.xs("five and prior", level="comparators")
        self.assertTrue(baseline["keep all"].equals(baseline["require repeat"]))
        self.assertEqual(
            baseline.xs(False, level="require_growth")["require repeat"].to_dict(),
            {"copd": 1, "osteo": 0, "alz": 5},
        )

    def test_prior_experiments_stay_fixed(self):
        other = self.data.copy()
        q = other["questions"].copy()
        j = q[q.original_plan].index[0]
        q.loc[j, "low"] += 0.01
        other["questions"] = q
        with self.assertRaises(ValueError):
            checked_repeat(other, selected(self.initial))
