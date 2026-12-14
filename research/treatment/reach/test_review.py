"""Regression checks for first selecting levels, then inspecting phenotypes."""

import unittest

import numpy as np
import pandas as pd

from review import at_levels, cell, covered, growth_references, response


def levels():
    return pd.DataFrame(
        {
            "study": "copd",
            "key": "a",
            "pert_dose": [0.041, 0.123, 0.37, 1.0, 1.1, 3.33, 10.0],
            "unbound": 1.15,
            "score": [0.0, 0.1, -0.2, 0.1, -0.11, 0.8, 0.5],
        }
    )


def growth():
    return pd.DataFrame(
        {
            "key": "a",
            "anchor": [0.625, 2.5, 10.0],
            "panel": [1.0, 0.7, 1.0],
            "A549": [0.91, 1.0, 0.35],
            "lines": 258,
        }
    )


class Review(unittest.TestCase):
    def test_level_choice_ignores_outcome(self):
        t = levels()
        for a in (t, t.assign(score=np.nan), t.sample(frac=1, random_state=22)):
            top, low = at_levels(a, "unbound")
            self.assertEqual(top.pert_dose.item(), 1.1)
            self.assertEqual(low.pert_dose.item(), 0.37)

    def test_limiting_pair(self):
        t = levels().assign(unbound=0.123)
        h, l = at_levels(t, "unbound")
        self.assertEqual(h.pert_dose.item(), 0.123)
        self.assertEqual(l.pert_dose.item(), 0.041)
        self.assertTrue(at_levels(t.assign(unbound=0.04), "unbound")[0].empty)
        self.assertTrue(at_levels(t.assign(unbound=0.041), "unbound")[1].empty)

    def test_missing_is_unresolved(self):
        t = levels().assign(unbound=np.nan)
        self.assertFalse(covered(t, "pert_dose", "unbound").any())
        self.assertTrue(covered(t, "pert_dose", "any").all())

    def test_duplicate_keys(self):
        t = levels()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            at_levels(pd.concat([t, t]), "unbound")

    def test_growth(self):
        t = levels()
        a = growth_references(t, growth()).set_index("pert_dose")
        self.assertEqual(a.loc[0.041, "growth"], "unknown")
        self.assertEqual(a.loc[10.0, "growth"], "warning")
        self.assertEqual(a.loc[3.33, "growth"], "warning")
        self.assertEqual(a.loc[1.0, "growth"], "clear")
        z = growth_references(t.assign(study="osteo"), growth())
        self.assertEqual(z.growth.iloc[-1], "clear")
        s = growth_references(t.assign(study="copd"), growth().assign(A549=np.nan))
        self.assertEqual(s.growth.iloc[-1], "unknown")

    def test_tie_selects_lower(self):
        q = levels().iloc[:1].assign(pert_dose=1.25)
        self.assertEqual(growth_references(q, growth()).anchor.item(), 0.625)

    def test_both_cell_doses(self):
        q = pd.DataFrame(
            {
                "um": [0.5, 5.0],
                "study": "copd",
                "key": "a",
                "outcome": ["fail", "pass"],
                "warning": [True, False],
                "unbound": 1,
                "third": 0.33,
                "triple": 3,
                "total": 6,
            }
        )
        _, s = cell(q)
        s = s.set_index("reference")
        self.assertEqual(s.loc["total", "parents"], 1)
        self.assertEqual(s.loc["total", "within"], 1)
        self.assertEqual(s.loc["total", "other_warning"], 1)
        self.assertEqual(s.loc["unbound", "within"], 0)

    def test_model_anchor_is_not_exposure(self):
        a = pd.DataFrame(
            [
                {
                    "study": "osteo",
                    "um": 3.0,
                    "key": "a",
                    "outcome": "pass",
                    "warning": False,
                    "unbound": 20,
                    "third": 6,
                    "triple": 20,
                    "total": 20,
                }
            ]
        )
        v, summary = cell(a)
        self.assertEqual(v.prompt_um.item(), 3)
        self.assertTrue(v.um.isna().all() and v.over_free.isna().all())
        self.assertEqual(summary.with_level.sum(), 0)
        self.assertEqual(summary.within.sum(), 1)
        self.assertTrue(v.any_candidate.item())
        self.assertFalse(v.unbound_candidate.item())

    def test_two_clear_levels(self):
        q = pd.DataFrame(
            [
                {
                    "key": "a",
                    "study": "copd",
                    "unbound": 3.5,
                    "third": 1.16,
                    "triple": 6,
                    "total": 6,
                }
            ]
        )
        v = levels().drop(columns="unbound").assign(pass_rna="pass", observed=1)
        s, _ = response(q, v, growth())
        self.assertEqual(s.set_index("limit").loc["unbound", "growth"], "warning")
        a, _ = response(q, v, growth().assign(A549=1, panel=1))
        self.assertTrue(a.set_index("limit").loc["unbound", "check"])
        self.assertEqual(a.set_index("limit").loc["third", "rna"], "pass")
        self.assertEqual(a.set_index("limit").loc["third", "growth"], "clear")


if __name__ == "__main__":
    unittest.main()
