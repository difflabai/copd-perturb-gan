"""Independent replay of first failures and exact family exclusions."""

import unittest
from itertools import combinations, product

import numpy as np
import pandas as pd

from common import PINS, REPO, load
from single_reading import ALT, FIRST, OUT, eligible, withheld


def read(part):
    return pd.concat([load(OUT / d / (part + ".csv")) for d in PINS], ignore_index=True)


class FirstPlate(unittest.TestCase):
    def test_possible_orders(self):
        for n in range(2, 8):
            for seq in product([False, True], repeat=n):
                a = np.array([seq])
                r = withheld(a, a, np.arange(n))
                possible = any(
                    not seq[j] and seq[l] and seq[h]
                    for j in range(n)
                    for l, h in combinations(range(n), 2)
                    if j not in (l, h)
                )
                self.assertEqual(r["miss_can_hide_pair"], possible if n >= 3 else None)
                self.assertEqual(
                    r[FIRST], (not seq[0] and all(seq[1:3])) if n >= 3 else None
                )
                self.assertEqual(
                    r[ALT], (not seq[0] and sum(seq[1:]) >= 2) if n >= 3 else None
                )

    def test_two_profiles_never_pool(self):
        a = np.array([[False, True, False, False], [False, False, True, False]])
        r = withheld(a, a, np.array(["same", "same", "different", "same"]))
        self.assertFalse(r[ALT])
        self.assertIsNone(r["outside_pair"])
        a[1, 3] = True
        s = withheld(a, a, np.array(["a", "a", "b", "b"]))
        self.assertTrue(s[ALT])
        self.assertFalse(s[FIRST])
        self.assertTrue(s["outside_pair"])

    def test_different_family(self):
        x = read("levels")
        x = x[(x.disease == "copd") & (x["view"] == "direct")]
        v = x[x.in_range & x.pert_dose.eq(0.0411523)]
        result = eligible(x, v.family.iloc[0], 0.0411523)
        self.assertEqual(result["two_families"], v.family.nunique() - 1)
        self.assertEqual(
            result["three_families"],
            v[v.plates.ge(3) & v.family.ne(v.family.iloc[0])].family.nunique(),
        )

    def test_hidden(self):
        g = read("groups")
        self.assertEqual((len(g), g.key.nunique(), g.plates.sum()), (1383, 229, 4016))
        first = g[g.first_miss]
        self.assertEqual(
            (len(first), first.plates.ge(3).sum(), first.later_hits.ge(2).sum()),
            (1375, 535, 6),
        )
        self.assertEqual(first.two_in_one_label.sum(), 4)
        self.assertEqual(first[first.two_in_first_group].name.tolist(), ["belinostat"])
        self.assertTrue(
            first[first.later_hits.ge(2)].different_project_hits.eq(0).all()
        )
        t = read("levels")
        d = t[t.in_range & t["view"].eq("direct") & t.first_miss]
        self.assertEqual(
            (
                d.remaining_positive.sum(),
                d[ALT].eq(True).sum(),
                d[FIRST].eq(True).sum(),
            ),
            (7, 6, 0),
        )
        self.assertEqual(
            t[t.ten & t["view"].eq("direct") & t.first_miss][ALT].eq(True).sum(), 14
        )
        for k in PINS:
            p = load(OUT / k / "plates.csv.gz")
            self.assertFalse(p.duplicated(["key", "pert_dose", "rna_plate"]).any())
            self.assertTrue(p[~p.in_range].pert_dose.eq(10).all())

    def test_gaps(self):
        x = read("gaps")
        self.assertEqual(
            x.groupby("stage").size().to_dict(),
            {
                "one repeat": 80,
                "single plates": 57,
                "no level": 415,
                "identity": 6,
                "exposure": 152,
            },
        )
        self.assertEqual(
            x[["full_records", "maximum", "cautious_maximum", "all_repeats_maximum"]]
            .sum()
            .tolist(),
            [1950, 1663, 1820, 1840],
        )
        s = read("single")
        t = s[s["view"].eq("direct")]
        self.assertEqual(
            (
                len(t),
                len(t.groupby(["key", "disease"])),
                t.three_families.gt(0).sum(),
                t.other_project_families.gt(0).sum(),
            ),
            (78, 57, 31, 21),
        )
        self.assertEqual(t[t.first_positive].name.tolist(), ["bupropion"])
        site = REPO / "docs/comparisons"
        self.assertEqual(len(load(site / "gap-types.csv")), 710)
        self.assertEqual(len(load(site / "repeat-groups.csv")), 1383)
        self.assertTrue((site / "single-readings.csv").is_file())


if __name__ == "__main__":
    unittest.main()
