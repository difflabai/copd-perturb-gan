"""Guard the panel choices and prevent changing the meaning of a match."""

import unittest
from types import SimpleNamespace

import pandas as pd

from common import PINS, load
from family_panels import CLOSE, EXACT, MINIMUM, OUT, choose, grids, matched, triple


class PanelTests(unittest.TestCase):
    def setUp(self):
        self.group = frozenset("ABC")
        self.keys = {f"k{j:02}": f"f{j:02}" for j in range(MINIMUM)}
        self.row = SimpleNamespace(disease="copd", low=0.1, high=0.3, n=3)
        self.a = {k: {0.1: self.group, 0.3: self.group} for k in self.keys}

    def test_hold_one_parent_per_family(self):
        first, second = triple(
            {"x": "a", "y": "a", "z": "b"},
            {k: set("BADC") for k in ["z", "y", "x"]},
            set("ABCD"),
        )
        self.assertEqual(first, ("A", "B", "C"))
        self.assertEqual(second, {"a": "x", "b": "z"})

    def test_do_not_combine_relatives_or_different_cells(self):
        low, high = 0.1, 0.3
        x = matched(
            {
                "x": {low: set("ABC")},
                "y": {high: set("ABC")},
                "z": {low: set("ABC"), high: set("DEB")},
            },
            low,
            high,
            1,
        )
        self.assertEqual(x, {(low, high): {"z": {"B"}}})
        self.assertEqual(
            matched({"x": {0.1: self.group, 0.199: self.group}}, 0.1, 0.199, 1), {}
        )

    def test_fixed_lines_are_stricter_than_shared_lines(self):
        keys = {**self.keys, "k99": "f99"}
        a = {**self.a, "k99": {0.1: set("ABD"), 0.3: set("ABD")}}
        row = SimpleNamespace(disease="copd", low=0.1, high=0.3, n=4)
        summary, info, picks = choose(row, {}, keys, a, set("ABCD"))
        self.assertEqual(summary["three_shared"], MINIMUM + 1)
        self.assertEqual(summary["fixed_three"], MINIMUM)
        self.assertEqual(info["cells"], "A|B|C")
        self.assertEqual(info["group"], EXACT)
        self.assertNotIn("f99", picks)

    def test_no_pooling_nearby_amounts(self):
        for k in list(self.keys)[:3]:
            self.a[k][0.2999] = self.a[k].pop(0.3)
        summary, info, picks = choose(self.row, {}, self.keys, self.a, self.group)
        self.assertEqual(summary["fixed_three"], MINIMUM - 3)
        self.assertEqual(summary["nearby_families"], 3)
        self.assertFalse(info or picks)

    def test_nearby_test_keeps_original_pair(self):
        for k in self.keys:
            self.a[k][0.2999] = self.a[k].pop(0.3)
        _, info, t = choose(self.row, {}, self.keys, self.a, self.group)
        self.assertEqual(info["group"], CLOSE)
        self.assertEqual(len(t), MINIMUM)
        self.assertEqual((info["tested_high"], self.row.high), (0.2999, 0.3))
        for k in self.keys:
            self.a[k][0.298] = self.a[k].pop(0.2999)
        self.assertFalse(choose(self.row, {}, self.keys, self.a, self.group)[1])

    def test_exact_match_has_priority(self):
        for k in self.keys:
            self.a[k][0.2999] = self.group
        self.keys["extra"] = "f99"
        self.a["extra"] = {0.1: self.group, 0.2999: self.group}
        _, info, parents = choose(self.row, {}, self.keys, self.a, self.group)
        self.assertEqual(info["group"], EXACT)
        self.assertEqual(len(parents), MINIMUM)

    def test_plate_and_line_guards(self):
        a = pd.DataFrame([{"key": "a", "pert_dose": 0.3, "line": "L", "plates": 2}])
        for x in (a.assign(plates=1), pd.concat([a, a])):
            with self.assertRaisesRegex(ValueError, "unreplicated"):
                grids(x)

    def test_released_memberships(self):
        design = load(OUT / "design.csv")
        for d in PINS:
            t = load(OUT / d / "members.csv")
            q = load(OUT / d / "questions.csv")
            self.assertEqual(set(q.panel.dropna()), set(t.panel))
            self.assertTrue(t.groupby("panel").family.nunique().ge(MINIMUM).all())
            self.assertTrue(set(q.family).isdisjoint(t.family))
            self.assertFalse(t.duplicated(["family", "panel"]).any())
            for level in ["low", "high"]:
                meta = design[design.disease.eq(d)].rename(columns={"pert_dose": level})
                self.assertEqual(
                    len(t),
                    len(
                        t.merge(
                            meta, on=["key", "family", "fold", level], validate="m:1"
                        )
                    ),
                )
