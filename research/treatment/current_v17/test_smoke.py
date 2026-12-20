import sys
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

import numpy as np

with patch.object(sys, "path", list(sys.path)):
    import smoke_chart as c
    import smoke_data as d
    import smoke_eval as e


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a, cls.x = d.load()

    def test_donors(self):
        self.assertEqual(self.a.person.nunique(), 3)
        self.assertEqual(self.a.groupby("person").size().tolist(), [18, 18, 18])
        with self.assertRaisesRegex(ValueError, "all 27 pairs"):
            d.metadata(self.x.columns[1:])
        cols = self.x.columns.tolist()
        cols[0] = cols[0].replace("646466", "642823")
        with self.assertRaisesRegex(ValueError, "donor"):
            d.metadata(cols)

    def test_orientation(self):
        y = e.observations(self.a, self.x)
        self.assertEqual(len(y), 9)
        np.testing.assert_allclose(
            y.loc[(1, 7)].values,
            (self.x.iloc[:, :6:2].to_numpy() - self.x.iloc[:, 1:6:2].to_numpy()).mean(
                1
            ),
        )
        with self.assertRaisesRegex(ValueError, "Pair order"):
            e.observations(self.a, self.x.iloc[:, ::-1])

    def test_unseen(self):
        r = np.random.default_rng(128)
        z = self.x.iloc[:580].to_numpy().T.copy()
        genes = self.x.index[:580].to_numpy(str)
        for p in d.PEOPLE:
            base, mask, _ = d.training(self.a, z, genes, p, "early")
            test = z.copy()
            bad = (self.a.person == p) | (self.a.day == 21)
            test[bad] = r.standard_normal(test[bad].shape) * 9.0
            self.assertEqual(
                base.signature(),
                d.training(self.a, test, genes, p, "early")[0].signature(),
            )
            self.assertEqual(mask.sum(), 24)
            self.assertEqual(set(base.donor[mask]), set(d.PEOPLE) - {p})

    def test_sign_reference(self):
        self.assertEqual(e.mean_flip(np.array([1.0, 1.0, 1.0])), 0.25)
        with self.assertRaisesRegex(ValueError, "donor"):
            e.mean_flip(np.ones(9))

    def test_unit_comparison(self):
        x = np.array([[1.0, 2.0, 3.0], [4.0, 1.0, 0.0]])
        w = np.array([1.0, -1.0])
        axis = e.ad.unit(np.array([1.0, 2.0, 3.0]))
        v, bt, _ = e.contrast(x, w, np.stack([w, -w]), np.stack([w, w]), axis[:, None])
        np.testing.assert_allclose(v[0], axis @ e.ad.unit(x[0] - x[1]))
        np.testing.assert_allclose(bt[:, 0], [v[0], -v[0]])
        with self.assertRaisesRegex(ValueError, "Invalid comparison"):
            e.contrast(x, np.zeros(2), None, np.stack([w, w]), axis[:, None])

    def test_decision(self):
        rows = c.scores(c.data())
        self.assertEqual([r[2] for r in rows], [3, 3, 0, 3])
        self.assertEqual([round(r[1], 3) for r in rows], [0.504, 0.543, -0.056, 0.05])
        self.assertEqual(ET.fromstring(c.chart()).attrib["role"], "img")
        self.assertEqual(c.chart(), c.OUT.read_text())

    def test_check_panel(self):
        u = c.data()
        with self.assertRaisesRegex(ValueError, "Panel changed"):
            c.scores(u.assign(genes=600))
        with self.assertRaisesRegex(ValueError, "Missing donor"):
            c.scores(u[u.person != 2])
