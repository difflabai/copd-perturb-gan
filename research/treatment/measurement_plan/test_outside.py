"""What can enter the test and when is a comparison complete?"""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import outside_freeze as of
import outside_inputs as oi
import outside_score as os
from common import PINS, load


class OtherFamilies(unittest.TestCase):
    def test_joint_exclusions(self):
        cards = load(oi.OUT / "eligibility.csv")
        self.assertEqual(
            cards.status.value_counts().to_dict(),
            {
                "unresolved": 51,
                "related": 140,
                "label": 1,
                "ambiguous name": 2,
                "eligible": 325,
            },
        )
        keep = cards[cards.status.eq("eligible")]
        self.assertTrue(keep.name.is_unique)
        self.assertTrue(keep.inchikey.is_unique)
        self.assertEqual(keep.family.nunique(), 305)
        self.assertFalse(
            set(keep.family) & set(cards.loc[cards.status.eq("related"), "family"])
        )
        design = load(oi.OUT / "design.csv")
        self.assertEqual(set(design.key), set(keep.key))
        self.assertTrue(
            design.family.equals(design.key.map(keep.set_index("key").family))
        )
        self.assertEqual(len(design), 2565)
        self.assertNotIn("label", design)
        self.assertTrue(design.fold.eq(-1).all())

    def test_no_reference_leak(self):
        # Three shared reference lines, one missing a plate at the high amount.
        # Related neural cells, target plates and a held label cannot fill it.
        rows = []
        base = {"key": "a", "name": "one", "inchikey": "A"}
        target = oi.ci.CELLS["alz"]
        for line in (target, "NEU", "X", "Y", "Z", "W", "OTHER"):
            for dose in (1, 2):
                for i in (0, 1):
                    rows.append(
                        dict(
                            **base,
                            pert_dose=dose,
                            line=line,
                            sample_id=str(len(rows)),
                            project_code="p",
                            rna_plate=(target if line == "OTHER" else line) + str(i),
                            rna_well="A",
                            pert_id="id",
                            blocked=line == "W"
                            or (line == "Z" and dose == 2 and i == 0),
                        )
                    )
        possible = pd.DataFrame([{**base, "pert_dose": i, "plates": 2} for i in (1, 2)])
        design = pd.Series([1], index=pd.MultiIndex.from_tuples([(1, 2)]))
        with patch.object(oi.mp, "primary", return_value=design):
            frame = pd.DataFrame(rows)
            self.assertTrue(oi.lines("alz", frame, possible)[0].empty)
            frame.loc[frame.line.eq("Z"), "blocked"] = False
            amounts, pairs, samples = oi.lines("alz", frame, possible)
            self.assertEqual(len(amounts), 2)
            self.assertEqual(list(pairs.available), ["X|Y|Z"])
            self.assertEqual(set(samples.line), {"X", "Y", "Z"})
            self.assertEqual(len(samples), 12)
            # An additional target plate would contradict the recorded total.
            frame.loc[frame.line.eq(target) & frame.pert_dose.eq(1), "blocked"] = True
            self.assertTrue(oi.lines("alz", frame, possible)[0].empty)

    def test_held_groups(self):
        for d in PINS:
            panel = oi.panel(d)
            self.assertFalse(
                set(panel.family) & set(load(oi.ei.OUT / "design.csv").family)
            )
            self.assertFalse(set(panel.key) & set(load(oi.ei.OUT / "design.csv").key))
        self.assertEqual(len(of.names()), 57)
        self.assertEqual(len(set(of.names())), 57)

    def setUp(self):
        self.q = pd.DataFrame(
            [
                ["a", "b", 1, 2, "X|Y|Z", "A", "B"],
                ["a", "c", 1, 2, "X|Y|Z", "A", "C"],
                ["b", "c", 1, 2, "X|Y|Z", "B", "C"],
            ],
            columns=of.ef.META,
        )
        self.v = self.q.assign(**{key: [1, 0, -1] for key in of.names()})

    def test_disallow_relatives_or_one_missing_line(self):
        with patch.object(of, "TOTALS", {"alz": (3, 3, 3, 3)}):
            of.verify("alz", self.q)
            for bad in (
                self.q.assign(lines="X|Y"),
                self.q.assign(family_a=["B", "A", "B"]),
                self.q.assign(b="a"),
                self.q.assign(high=np.nan),
            ):
                with self.assertRaises(ValueError):
                    of.verify("alz", bad)

    def test_complete_and_unchanged_predictions(self):
        of.validate(self.v, self.q)
        for bad in (
            self.v.iloc[::-1],
            self.v.drop(columns=of.names()[0]),
            self.v.assign(**{of.names()[0]: 0}),
            self.v.assign(**{of.names()[-1]: -2}),
        ):
            with self.assertRaises(ValueError):
                of.validate(bad, self.q)

    def test_ties_and_alignment(self):
        measured = self.q.assign(minimum=[1, -1, 0])
        result = os.choices(measured, self.v)
        self.assertTrue(result.iloc[0].eq(1).all())
        self.assertTrue(result.iloc[1].eq(0.5).all())
        self.assertTrue(result.iloc[2].isna().all())
        with self.assertRaises(ValueError):
            os.choices(measured, self.v.iloc[::-1])

    def test_only_one_signal_and_unknowns(self):
        # Exactly one drug passes in the first and third comparisons.
        flags = {
            rule + "_" + view: [False, True, False]
            for view in os.mx.VIEWS
            for rule in ("split", "every")
        }
        t = pd.DataFrame(
            dict(
                key=list("abc"),
                low=1,
                high=2,
                growth=["clear", "unknown", "warning"],
                **flags,
            )
        )
        raw = self.q.assign(sole_hit=[True, False, True])
        r = os.repeat_hits(t, raw, self.v)
        self.assertEqual(len(r), 4 * len(of.names()))
        for k, v in {
            "compounds": 1,
            "sole": 2,
            "unknown": 2,
            "warning": 0,
            "picked": 0,
            "points": 0,
        }.items():
            self.assertTrue(r[k].eq(v).all())
        with self.assertRaises(ValueError):
            os.repeat_hits(t.iloc[:-1], raw, self.v)
        with self.assertRaises(ValueError):
            os.repeat_hits(t, raw.assign(sole_hit=True), self.v)


if __name__ == "__main__":
    unittest.main()
