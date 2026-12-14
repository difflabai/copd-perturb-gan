"""Test the concentration allocator and the order of averaging."""

import unittest

import numpy as np
import pandas as pd

import cilia_inference as c


class Choices(unittest.TestCase):
    def setUp(self):
        self.panel = pd.read_csv(c.HERE / "panel.csv", dtype=str)
        self.names = self.panel.name + "@" + self.panel.um

    def test_zero(self):
        x = pd.DataFrame({"drug": [1, 0], "blank": [0, 0]}, index=["g1", "g2"])
        y = pd.DataFrame({"reverse": [-2, 0], "marker": [0, 0]}, index=x.index)
        z = c.scores(x, y)
        self.assertEqual(
            z.query("rule=='reverse' and exposure=='drug'").score.item(), -1.0
        )
        self.assertTrue((z.loc[z.rule == "marker", "score"] == 0).all())

    def test_winner_does_not_depend_on_row_order(self):
        pair = pd.DataFrame({"score": [0.2, 0.2], "id": ["x", "y"]})
        self.assertEqual(c.choose(pair), c.choose(pair.iloc[::-1]))
        self.assertTrue(c.choose(pair)[1])
        pair.loc[0, "score"] += 1e-6
        self.assertEqual(c.choose(pair), ("x", False))
        with self.assertRaises(ValueError):
            c.choose(pair.iloc[:1])
        pair.loc[0, "score"] = np.nan
        with self.assertRaises(ValueError):
            c.choose(pair)

    def test_average_before_scoring(self):
        rules = [r for r in c.RULES if r not in ("constant", "lower")]
        ref = pd.DataFrame({r: [1.0, 0.0] for r in rules}, index=["x", "y"])

        def make_vector(n):
            low, high = (
                ([2.0, 0.0], [0.0, 2.0]) if n < 2 else ([-7.0, 0.0], [0.0, -1.0])
            )
            return pd.DataFrame(
                np.array([low, high] * 4).T, index=ref.index, columns=self.names
            )

        basis = {p: ref for p in c.PROFILES}
        data = {
            p: {s: make_vector(i) for i, s in enumerate(c.SEEDS)} for p in c.PROFILES
        }
        scores = c.predictions(data, basis)
        table, picks = c.allocation(scores, self.panel)
        primary = table[table.rule == "pg3000"]
        self.assertTrue((~primary.query("check=='full'").selected_low).all())
        self.assertTrue(
            primary[primary.check == f"omit_{c.SEEDS[-1]}"].selected_low.all()
        )
        self.assertTrue(table.query("rule=='constant'").tie.all())
        self.assertTrue(table.query("rule=='lower'").selected_low.all())
        self.assertTrue(all(len(v) == 4 for v in picks.values()))
        self.assertEqual(
            picks, c.allocation(scores.sample(frac=1, random_state=34), self.panel)[1]
        )
        with self.assertRaises(AssertionError):
            c.allocation(scores.iloc[1:], self.panel)


if __name__ == "__main__":
    unittest.main()
