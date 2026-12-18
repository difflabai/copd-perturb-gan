"""Protect the counts and exact directions shown to readers of the offline tool."""

import json
import unittest

import pandas as pd

from budget_page import HERE, SOURCES, calculator, load, reader_sheet, selected, verify


class Scenario(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {s: load(HERE / "budget" / (s + ".csv")) for s in SOURCES}
        cls.tests = selected(cls.data)
        cls.app = json.loads(calculator(cls.data, cls.tests))

    def test_budgets_and_ranges(self):
        verify(self.data, self.tests)
        stage_summary = {
            "copd": ([0, 4, 11, 14], [1, 6, 18, 28], [10, 7, 1, 0]),
            "osteo": ([0, 4, 7, 8], [2, 13, 23, 28], [7, 4, 1, 0]),
            "alz": ([0, 11, 37, 46], [0, 0, 8, 28], [20, 13, 1, 0]),
        }
        self.assertEqual(set(self.app), set(stage_summary))
        for d, (totals, exact, widest) in stage_summary.items():
            tests = self.app[d]["tests"]
            rows = self.app[d]["results"]
            self.assertEqual(len(rows), 28)
            for stage in range(4):
                done = {i for i, t in enumerate(tests) if t["stage"] <= stage}
                left = [len(set(row["plus"] + row["minus"]) - done) for row in rows]
                self.assertEqual(
                    (len(done), left.count(0), max(left)),
                    (totals[stage], exact[stage], widest[stage]),
                )

    def test_against_lists(self):
        # Establish signs from the original ten picks without using the effects.
        picks = self.data["picks"]
        for d, obj in self.app.items():
            tables = picks[picks.disease.eq(d)]
            for i, t in enumerate(obj["tests"]):
                hit = tables[tables.key.eq(t["key"])]
                self.assertTrue(len(hit) > 0 and hit.open.all())
                self.assertTrue(
                    hit.low.eq(float(t["low"])).all()
                    and hit.high.eq(float(t["high"])).all()
                )
                self.assertTrue(hit.warning.eq(t["growth"] == "Warning").all())
                self.assertTrue(
                    hit.growth.eq(t["growth"] == "Two readings in range").all()
                )
                appeared = set(zip(hit.version, hit.method))
                changes = 0
                for row in obj["results"]:
                    first = (row["version"], row["method"]) in appeared
                    second = (row["version"], row["against"]) in appeared
                    self.assertEqual(i in row["plus"], first and not second)
                    self.assertEqual(i in row["minus"], second and not first)
                    changes += first != second
                self.assertEqual(t["affects"], changes)

    def test_decision_examples(self):
        t = self.tests.set_index(["disease", "name"])
        for ident, n in [
            (("copd", "clotrimazole"), 13),
            (("osteo", "rabeprazole"), 10),
        ]:
            sample = t.loc[ident]
            self.assertTrue(sample.shared and sample.under_peak and sample.matched)
            self.assertEqual(sample.influence, n)
        b = self.data["bounds"]
        latest = b[b.version.eq("matched")]
        old = latest[latest.reference.eq("Prior ParticleGAN 251")].set_index("disease")
        self.assertEqual(old.loc["copd", "shared"], 9)
        self.assertEqual(old.loc["osteo", "maximum"], 0)
        mean = latest[latest.disease.eq("osteo") & latest.reference.eq("Mean")]
        self.assertEqual(mean.shared.tolist(), [9, 9])
        p = self.data["picks"]

        def named(d, method):
            return p[p.disease.eq(d) & p.version.eq("matched") & p.method.eq(method)]

        c = set(named("copd", "ParticleGAN 251").name)
        e = set(named("copd", "Prior ParticleGAN 251").name)
        self.assertEqual(c - e, {"moclobemide"})
        self.assertEqual(e - c, {"clotrimazole"})
        alz = named("alz", "ParticleGAN 251")
        self.assertEqual(alz[alz.warning].name.tolist(), ["mycophenolate mofetil"])
        self.assertEqual(int(named("alz", "Direct ridge").warning.sum()), 0)

    def test_download(self):
        frame = reader_sheet(self.tests)
        self.assertEqual(sorted(frame.groupby("Group").size()), [13, 19, 36])
        self.assertEqual(frame.groupby("Study").size().tolist(), [46, 14, 8])
        self.assertTrue(frame["Lower amount (µM)"].astype(float).equals(self.tests.low))
        self.assertTrue(
            frame["Higher amount (µM)"].astype(float).equals(self.tests.high)
        )
        self.assertEqual(
            frame["Comparisons affected"].tolist(), self.tests.influence.tolist()
        )
        self.assertEqual(frame["ChEMBL parent"].tolist(), self.tests.key.tolist())
        self.assertTrue(frame["Readings for a pass"].eq(4).all())
        self.assertEqual(frame["Latest search"].eq("Yes").sum(), 60)

    def test_stale_effects(self):
        e = self.data["effects"]
        j = e[e.open].index[0]
        broken = e.copy()
        broken.loc[j, "direction"] *= -1
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            calculator(dict(self.data, effects=broken), self.tests)

    def test_no_hidden_misjoins(self):
        q = self.data["questions"]
        j = q[q.shared].index[0]
        bad = q.copy()
        bad.loc[j, "low"] += 0.01
        with self.assertRaises(ValueError):
            selected(dict(self.data, questions=bad))
        bad = pd.concat([q, q.iloc[[j]]])
        with self.assertRaises(ValueError):
            selected(dict(self.data, questions=bad))

    def test_embedded_names(self):
        copy = self.tests.copy()
        copy.loc[copy.index[0], "name"] = "a</script>test"
        raw = calculator(self.data, copy)
        self.assertNotIn("<", raw)
        self.assertIn(
            "A</script>test",
            [t["name"] for v in json.loads(raw).values() for t in v["tests"]],
        )
