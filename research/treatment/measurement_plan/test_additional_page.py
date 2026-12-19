"""Keep the distinction between measurements, predictions and decisions visible."""

import unittest
from unittest.mock import patch
from display import HERE, more_checks, load


class TestAdditionalPage(unittest.TestCase):
    def test_complete_panels(self):
        plot, grid, tables = more_checks()
        self.assertEqual(plot.count("95% interval"), 8)
        self.assertIn("49.6%", plot)
        self.assertIn("45 families", grid)
        self.assertIn("55.5% / 53.3%", grid)
        self.assertEqual(len(tables["training-support"]), 162)
        self.assertEqual(int(tables["other-families"].comparisons.sum()), 133091)
        self.assertEqual(tables["other-families"].unique_hits.sum(), 0)
        self.assertTrue((tables["other-compounds"].only_hits == 0).all())

    def mutate(self, path, col, value):
        def reader(name, *a, **kw):
            t = load(name, *a, **kw)
            if name == HERE / path:
                t.loc[:, col] = value
            return t

        return patch("display.load", reader)

    def test_no_silent_signal(self):
        with (
            self.mutate("outside/tests.csv", "positive_pairs", 1),
            self.assertRaisesRegex(ValueError, "coverage"),
        ):
            more_checks()

    def test_no_silent_promotion(self):
        with (
            self.mutate("batches/decisions.csv", "credit", True),
            self.assertRaisesRegex(ValueError, "Ranking"),
        ):
            more_checks()

    def test_no_silent_loss(self):
        with (
            self.mutate("outside/results.csv", "complete", False),
            self.assertRaisesRegex(ValueError, "Mismatched"),
        ):
            more_checks()

    def test_no_causal_claim(self):
        with (
            self.mutate("thinning/decisions.csv", "larger_than_random", True),
            self.assertRaisesRegex(ValueError, "attribution"),
        ):
            more_checks()

    def test_same_pairs(self):
        with (
            self.mutate("thinning/results.csv", "accuracy", 0.51),
            self.assertRaisesRegex(ValueError, "replay"),
        ):
            more_checks()


if __name__ == "__main__":
    unittest.main()
