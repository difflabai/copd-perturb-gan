"""Synthetic regression tests. These tests read no evidence tables."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from benchmark import assess, block_limits, projected
from check_mapping import ARR_IDS, COPD, split
from clinical import matches, novel
from genetics import combine
from provenance import narrow
from rank_targets import AXES, collapse
from resources import LABELS, SCORES, TRAITS, K, percentile, picks, save


def fixture():
    x = np.arange(K + 10)
    frame = pd.DataFrame(
        {
            "target": [f"T{i:02d}" for i in x],
            "gene": [f"G{i:02d}" for i in x],
            "chromosome": (x % 4).astype(str),
        }
    )
    for key in SCORES:
        frame[key] = x
    return frame


class Selection(unittest.TestCase):
    def test_ties_by_id(self):
        d = fixture().iloc[::-1]
        d["separate"] = 1.0
        self.assertEqual(
            picks(d, SCORES)[LABELS["separate"]], [f"G{i:02d}" for i in range(K)]
        )
        self.assertEqual(percentile(d.separate).nunique(), 1)

    def test_unique(self):
        d = fixture()
        with self.assertRaises(ValueError):
            picks(pd.concat([d, d]), SCORES)
        d.loc[0, "google"] = np.nan
        with self.assertRaises(ValueError):
            picks(d, SCORES)

    def test_signed_mean(self):
        d = pd.DataFrame(
            {f"{fold}-{a}": [v] for a in AXES for fold, v in [("a", 1), ("b", -1)]}
        )
        self.assertTrue(collapse(d).eq(0).all().all())
        with self.assertRaises(ValueError):
            collapse(d.rename(columns={"a-separate": "c-separate"}))

    def test_study_max(self):
        d = fixture()
        y = combine(d, pd.DataFrame({"targetId": ["T00", "T00"], "score": [0.32, 0.8]}))
        self.assertEqual(y.genetics.sum(), 0.8)
        self.assertAlmostEqual(y.pg_genetics[0], 0.5 * (0.8 + 1 / len(d)))

    def test_ids_and_stages(self):
        x = pd.DataFrame(
            {
                "clinicalStage": [
                    "PHASE_1_2",
                    "PHASE_2",
                    "PHASE_2_3",
                    "PHASE_3",
                    "PREAPPROVAL",
                    "APPROVAL",
                    "PHASE_4",
                    "WITHDRAWAL",
                    "UNKNOWN",
                ]
            }
        )
        self.assertEqual(list(matches(x, False).index), [1, 2, 3, 4, 5, 6])
        self.assertEqual(list(matches(x, True).index), [5])

    def test_two_targets(self):
        d = fixture()
        d["change_separate"] = d.separate
        d["pg_genetics"] = d.separate / len(d)
        d["genetics"] = 0.5
        d.loc[28, "genetics"] = 0.49999
        meds = pd.DataFrame(
            {
                "target": ["T29", "T28", "T27", "T27", "T25", "T24"],
                "drug": list("abcdef"),
                "actionType": "binder",
                "mechanismOfAction": "binds",
            }
        )
        early = pd.DataFrame({"targetId": ["T29"], "clinicalStage": "PHASE_1"})
        t = novel(d, early, meds)
        self.assertEqual(list(t.target), ["T27", "T27", "T25"])

    def test_no_locus_as_patient(self):
        d = fixture()
        truth = d.index >= 20
        f = pd.DataFrame({"targetId": d.target[truth], "ref": "same"})
        m, _ = assess(d, projected(d, 0), 0, truth, f)
        self.assertTrue((m.hits == 10).all() and (m.records == 1).all())
        self.assertFalse(m.primary_pass.any())

    def test_pairing(self):
        d = fixture()
        x = (d.index % 2) == 0
        np.testing.assert_array_equal(block_limits(d, x, x), [0, 0])
        y = (d.index % 2) == 1
        d["chromosome"] = (d.index // 2).astype(str)
        np.testing.assert_array_equal(block_limits(d, x, y), [0, 0])

    def test_source_label(self):
        name = TRAITS["alz"]
        d = pd.DataFrame(
            {
                "trait": ["disease"] * 5 + ["late_onset"],
                "traitFromSource": [
                    "Alzheimer’s disease",
                    "Alzheimer's disease (MTAG)",
                    "Alzheimer disease",
                    "Alzheimer disease",
                    "polygenic score",
                    "Alzheimer disease",
                ],
                "nCases": [5, 5, 0, 5, 5, 5],
                "nControls": 10,
                "diseaseIds": [name, name, name, name + "|EFO_123", name, name],
            }
        )
        self.assertEqual(
            narrow("alz", d).tolist(), [True, False, False, False, False, False]
        )

    def test_other_evidence_still_counts(self):
        ev = pd.DataFrame(
            {
                "targetId": ["A", "A", "B", "B", "C", "D"],
                "score": [0.8, 0.7, 0.51, 0.49, 0.1, 0.82],
                "diseaseId": [COPD] * 5 + [ARR_IDS["26.12"]],
                "studyLocusId": ["a", "b", "a", "b", "c", "a"],
            }
        )
        rows, only = split(ev, {"a"}, 0.5)
        self.assertEqual(only, {"B"})
        self.assertEqual((rows["targets"], rows["after_exclusion"]), (2, 1))
        self.assertEqual((rows["records"], rows["sets"], rows["also_other"]), (3, 2, 1))
        self.assertEqual(split(ev, {"a"}, 0)[1], set())
        self.assertEqual(split(ev, {"a"}, 0.8)[1], {"A"})

    def test_freeze(self):
        d = fixture()
        with TemporaryDirectory() as path:
            f = Path(path) / "d.csv.gz"
            save(f, d, True)
            save(f, d, False)
            with self.assertRaises(ValueError):
                save(f, d.iloc[:-1], False)


if __name__ == "__main__":
    unittest.main()
