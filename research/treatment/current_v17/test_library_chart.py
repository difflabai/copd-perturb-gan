import unittest
import xml.etree.ElementTree as ET

import library_chart as c


class LibraryChart(unittest.TestCase):
    def test_five_per_setting(self):
        self.assertEqual(
            c.counts(c.data()),
            [
                ("Starting rule", 0, 2),
                ("ParticleGAN", 0, 2),
                ("No CellGemma", 0, 2),
                ("CellGemma¹", 1, 1),
                ("Chemistry²", 3, 2),
            ],
        )
        self.assertEqual(ET.fromstring(c.chart()).attrib["role"], "img")
        self.assertEqual(c.chart(), c.OUT.read_text())

    def test_missing_pick(self):
        x = c.data()
        j = x.index[x.rule.eq("ParticleGAN")][0]
        with self.assertRaisesRegex(ValueError, "Broken budget"):
            c.counts(x.drop(index=j))

    def test_changed_measurement(self):
        x = c.data().copy()
        j = x.index[x.rule.eq("Morgan ridge")][0]
        x.loc[j, "hit"] = not x.loc[j, "hit"]
        with self.assertRaisesRegex(ValueError, "Mismatch"):
            c.counts(x)
