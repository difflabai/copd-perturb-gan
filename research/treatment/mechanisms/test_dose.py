"""Protect cutoffs, identity checks, plate normalization and clustered rank estimates."""

from unittest import TestCase

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import gdsc
from dose import association, attach, gate, keep_cells, midrank, nearest, preferred, row


class TestDose(TestCase):
    def test_stereo(self):
        k = "A" * 14
        left = pd.DataFrame({"structure": [k + "-b"]})
        p = pd.DataFrame({"key": ["a"], "inchikey": [k + "-a"]})
        self.assertEqual(attach(left, p).identity.tolist(), ["connectivity only"])
        p.loc[1] = ["c", k + "-c"]
        self.assertTrue(attach(left, p).empty)
        p.loc[1] = ["b", k + "-b"]
        self.assertEqual(attach(left, p).key.tolist(), ["b"])

    def test_str(self):
        x = pd.DataFrame(index=["q", "r_FAILED_STR"], data={"drug": [2.0, 3.0]})
        m = pd.DataFrame(
            {"row_name": ["q", "r"], "passed_str_profiling": ["TRUE", "FALSE"]}
        )
        self.assertEqual(keep_cells(x, m).index.tolist(), ["q"])
        m.loc[1, "passed_str_profiling"] = "TRUE"
        with self.assertRaises(ValueError):
            keep_cells(x, m)

    def test_doses(self):
        x = pd.DataFrame(
            {
                "experiment_id": [1, 1, 2, 2],
                "master_cpd_id": 2,
                "cpd_conc_umol": [1.25, 0.8, 2, 3],
            }
        )
        self.assertEqual(nearest(x, 1).cpd_conc_umol.tolist(), [0.8])
        self.assertEqual(nearest(x, 2.5).cpd_conc_umol.tolist(), [3.0])
        self.assertTrue(nearest(x, 10).empty)
        x.loc[0, "cpd_conc_umol"] = 0
        with self.assertRaises(ValueError):
            nearest(x, 2)

    def test_preferred(self):
        m = pd.DataFrame(
            {"column_name": ["c1", "c2"], "screen_id": ["MTS010", "HTS002"]}
        )
        a, b = preferred(m)
        self.assertEqual(a.column_name.tolist(), ["c1"])
        self.assertEqual(b.column_name.tolist(), ["c2"])
        a, b = preferred(m.iloc[1:])
        self.assertEqual(len(a), 1)
        self.assertTrue(b.empty)

    def test_decision(self):
        self.assertEqual(gate([0.81, np.nan]), "incomplete")
        self.assertEqual(gate([0.8, np.nan]), "drop")
        self.assertEqual(gate([0.801, 1.2]), "advance to function")
        a = row("k", "full", "x", 1, pd.Series(np.ones(99)), pd.Series([1.0, 1.1]), 35)
        self.assertEqual(a["A549"], 1.0)
        self.assertTrue(np.isnan(a["panel"]))

    def test_repeated_ties(self):
        r = np.array([1.0, 4.0, 2.0, 2.0, 4.0])
        w = np.array([[3, 2, 0, 1, 1], [0, 0, 1, 4, 1]])
        h = midrank(w, r)
        for i, weights in enumerate(w):
            expanded = np.repeat(r, weights)
            predicted = np.repeat(h[i], weights)
            np.testing.assert_allclose(predicted + 0.5, pd.Series(expanded).rank())

    def test_whole_families(self):
        n = 22
        rng = np.random.default_rng(9)
        t = pd.DataFrame(
            {
                "family": np.repeat(np.arange(n), 2),
                "rna": rng.integers(8, size=2 * n),
                "signal": rng.integers(10, size=2 * n),
                "hit": False,
            }
        )
        a = association(t, n=57)
        draws = np.random.default_rng(731).integers(n, size=(57, n))
        z = []
        for order in draws:
            tx = t.iloc[np.column_stack([order * 2, order * 2 + 1]).ravel()]
            z.append(spearmanr(tx.rna, -tx.signal).statistic)
        np.testing.assert_allclose(
            [a["q025"], a["q975"]], np.quantile(z, [0.025, 0.975]), atol=1e-12
        )
        self.assertEqual(association(t.head(30))["draws"], 0)


class TestWells(TestCase):
    def experiment(self):
        tags = ["L1-D1-S"] + ["NC-1"] * 6 + ["B"] * 3
        return pd.DataFrame(
            {
                "TAG": tags,
                "DRUG_ID": [153] + [np.nan] * 9,
                "CONC": [1] + [np.nan] * 9,
                "INTENSITY": [60] + [110] * 6 + [10] * 3,
                "POSITION": np.arange(10),
                "series": 1,
                "ASSAY": "Glo",
                "DURATION": "3",
                "SANGER_MODEL_ID": "SIDM00903",
                "line": "A549",
                "BARCODE": "x",
                "SCAN_ID": "y",
            }
        )

    def test_controls(self):
        x = self.experiment()
        y = x.iloc[[0]].copy()
        y["TAG"] = "DMSO"
        z = pd.DataFrame(gdsc.summarize_plate(pd.concat([x, y]), [153]))
        self.assertEqual(len(z), 4)
        self.assertAlmostEqual(z.relative.iloc[0], 0.5)
        self.assertAlmostEqual(z.relative.iloc[1], 60 / 110)
        self.assertTrue(z.relative.iloc[2:].isna().all())
        a = gdsc.aggregate(z)
        self.assertEqual(a.verified.sum(), 2)
        points = gdsc.nearest(a)
        self.assertEqual(points.median_signal.notna().sum(), 2)
        self.assertEqual(set(points.anchor[points.median_signal.notna()]), {1.0})

    def test_solvent_identifiers_and_concentrations(self):
        x = self.experiment()
        x.loc[1:6, "DRUG_ID"] = 4000
        row = gdsc.summarize_plate(x, [153])[0]
        self.assertEqual(row["n_control"], 6)
        self.assertEqual(row["n_blank"], 3)
        self.assertAlmostEqual(row["relative"], 0.5)
        for position, field, value, reason in (
            (1, "DRUG_ID", 153, "few controls"),
            (1, "CONC", 0.2, "few controls"),
            (8, "DRUG_ID", 4000, "few blanks"),
            (8, "CONC", 1, "few blanks"),
        ):
            with self.subTest(position=position, field=field):
                y = x.copy()
                y.loc[position, field] = value
                self.assertEqual(gdsc.summarize_plate(y, [153])[0]["missing"], reason)
        x.loc[1:6, "TAG"] = "NC-0"
        self.assertEqual(gdsc.summarize_plate(x, [153])[2]["missing"], "few controls")

    def test_public_control_counts(self):
        from pathlib import Path

        root = Path(__file__).resolve().parent / "dose"
        raw = pd.read_csv(root / "sanger_plates.csv")
        solvent = raw[raw.control.eq("NC-1") & raw["subtract"]]
        self.assertEqual(solvent[solvent.series.eq(1)].relative.count(), 0)
        second = solvent[solvent.series.eq(2)]
        self.assertEqual(second.relative.count(), 721)
        self.assertEqual(second.BARCODE.nunique(), 44)
        self.assertEqual(second.n_control.min(), 110)
        targets = pd.read_csv(root / "sanger_one.csv").dropna(subset=["median_signal"])
        self.assertCountEqual(targets.name, ["linsitinib", "luminespib"])
        self.assertFalse(targets.match.eq("full").any())

    def test_missing(self):
        x = self.experiment()
        self.assertEqual(
            gdsc.summarize_plate(x.drop(index=2), [153])[0]["missing"], "few controls"
        )
        self.assertEqual(
            gdsc.summarize_plate(x.drop(index=9), [153])[0]["missing"], "few blanks"
        )
        x.loc[1:6, "INTENSITY"] = 10
        self.assertEqual(
            gdsc.summarize_plate(x, [153])[0]["missing"], "invalid denominator"
        )
        y = x.iloc[[0]].copy()
        y["TAG"] = "L2-D2-S"
        self.assertEqual(gdsc.summarize_plate(pd.concat([x, y]), [153]), [])
