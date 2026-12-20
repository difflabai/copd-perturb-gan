"""Check published summaries against individual run results and held-out algebra."""

import hashlib
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

import former_adjust as adjust
import former_chart as chart
import former_forecast as fc

ROOT = Path(__file__).resolve().parent / "former"
PG = "ParticleGAN"
MEASURED = ["direct", "compressed", "complete"]


def read(name):
    return pd.read_csv(ROOT / (name + ".csv"))


class Former(unittest.TestCase):
    def test_holdout(self):
        g = np.random.default_rng(26)
        x = g.normal(size=(17, 3))
        x[[1, 5], 1] = np.nan
        y = g.normal(size=17)
        q = fc.leaveout(x)
        self.assertFalse(q.diagonal().any())
        for j in range(17):
            train = np.delete(np.arange(len(x)), j)
            z = np.c_[
                np.where(np.isnan(x), np.nanmedian(x[train], axis=0), x),
                np.isnan(x[:, 1]),
            ]
            fit = LinearRegression().fit(z[train], y[train])
            self.assertAlmostEqual(fit.predict(z[[j]])[0], (q @ y)[j])
            copy = x.copy()
            copy[j] = 1e5
            np.testing.assert_allclose(
                fc.scale(copy, train)[train], fc.scale(x, train)[train]
            )
        with self.assertRaises(ValueError):
            fc.smoother(x, [0, 1, 2], [2])

    def test_adjust(self):
        g = np.random.default_rng(19)
        t = g.normal(size=(22, 2))
        y = t @ g.normal(size=(2, 120)) + g.normal(size=(22, 120))
        ix = np.arange(15)
        pred = LinearRegression().fit(t[ix], y[ix]).predict(t)
        np.testing.assert_allclose(adjust.remove(y, t, ix), y - pred, atol=1e-10)
        y[15:] += 1000
        t[15:] -= 1000
        np.testing.assert_allclose(
            adjust.remove(y, t, ix)[ix], (y - pred)[ix], atol=1e-10
        )
        with self.assertRaises(ValueError):
            adjust.remove(y, t, ix[:5])

    def test_archive(self):
        m = json.loads((ROOT / "label_fits.json").read_bytes())
        self.assertEqual(
            hashlib.sha256((ROOT / "label_fits.npz").read_bytes()).hexdigest(),
            m["sha256"],
        )
        self.assertEqual(m["completed"], m["models"])
        self.assertEqual(m["particle_release"], "0.19.0")
        self.assertEqual(m["before_caching"], (200 + 12) * 3 * 2)
        for name, digest in json.loads((ROOT / "adjusted/lock.json").read_bytes())[
            "models"
        ].items():
            self.assertEqual(
                hashlib.sha256(
                    (ROOT / "adjusted/models" / name).read_bytes()
                ).hexdigest(),
                digest,
            )

    def test_shuffles(self):
        a = read("experiments")
        b = read("labels")
        b = b[b.comparison == "sample"].set_index(
            ["method", "test"], verify_integrity=True
        )
        ed = read("forecasts").set_index("method", verify_integrity=True)
        for err, gain in [("mse", "gain"), ("mae", "absolute_gain")]:
            u = a[a.group == "assignment"].pivot(
                index="index", columns="method", values=err
            )
            self.assertEqual(u.shape, (200, 4))
            self.assertFalse(u.isna().any().any())
            val = ed.loc["clinical", err] - u
            if err == "mse":
                val /= ed.loc["clinical", err]
            for k in [PG, *MEASURED]:
                self.assertAlmostEqual(val.loc[0, k], b.loc[(k, gain), "observed"])
                self.assertEqual(
                    int((val[k] >= val.loc[0, k] - 1e-10).sum()),
                    b.loc[(k, gain), "at_least"],
                )
            extra = val[PG] - val[MEASURED].max(axis=1)
            self.assertEqual(
                int((extra >= extra.loc[0] - 1.0e-10).sum()),
                b.loc[(PG, "extra_" + gain), "at_least"],
            )
            self.assertAlmostEqual(
                extra.loc[0], b.loc[(PG, "extra_" + gain), "observed"]
            )

    def test_repeated(self):
        a = read("experiments")
        b = read("forecasts").set_index("method")
        c = read("label_decision").iloc[0]
        clinical = []
        rna = []
        for k, t in a[a.group == "split"].groupby("index"):
            s = t.set_index("method", verify_integrity=True)[["mae", "mse"]]
            self.assertCountEqual(s.index, [PG, *MEASURED])
            clinical.append((s.loc[PG] < b.loc["clinical", s.columns]).all())
            rna.append((s.loc[PG] < s.loc[MEASURED].min()).all())
        self.assertEqual(len(rna), 12)
        self.assertEqual(sum(clinical), c.clinical_wins)
        self.assertEqual(sum(rna), c.both_wins)
        self.assertTrue(c.lead)
        self.assertFalse(c.prefer_model)
        self.assertFalse(read("adjusted/diagnostic").passes.any())
        self.assertFalse(read("decision").warrants_new_test.any())

    def test_chart(self):
        self.assertEqual(chart.svg(), chart.OUT.read_text())
        ET.fromstring(chart.svg())
        self.assertEqual(read("omissions").positive.item(), 33)
        self.assertTrue(read("curves").training.is_monotonic_increasing)
        for name in ("clinical", "former+direct+all", "clinical+model"):
            self.assertIn(
                f"{read('forecasts').set_index('method').loc[name, 'mae']:.1f}",
                chart.svg(),
            )


if __name__ == "__main__":
    unittest.main()
