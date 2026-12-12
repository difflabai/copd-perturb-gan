"""Tests use artificial data or published aggregates."""

import unittest
from itertools import product

import numpy as np
import pandas as pd
from statsmodels.duration.hazard_regression import PHReg

from accuracy import bootstrap, frozen, weights
from bounds import repeat_moderate
from decoding import alternatives
from events import combine, cox, holm, rr
from survival import HERE, split


class Attacks(unittest.TestCase):
    def test_cox(self):
        study = pd.DataFrame(
            {
                "day": [1, 1, 2, 3, 4, 4, 4, 5, 6, 7],
                "arm": [1, 0, 1, 1, 0, 0, 1, 0, 0, 1],
                "event": [1, 1, 0, 1, 0, 1, 1, 1, 0, 0],
            }
        )
        model = PHReg(study.day, study[["arm"]], status=study.event, ties="efron").fit()
        b, s = model.params[0], model.bse[0]
        np.testing.assert_allclose(
            cox(study),
            [np.exp(b), np.exp(b - 1.96 * s), np.exp(b + 1.96 * s), model.pvalues[0]],
            rtol=1e-9,
        )
        with self.assertRaises(ValueError):
            cox(study.assign(event=0))

    def test_weights(self):
        ref = pd.DataFrame({"day": [1, 2, 4, 5], "event": [0, 1, 0, 1]})
        held = pd.DataFrame({"day": [1, 2, 2, 3], "event": [1, 0, 1, 1]})
        y, w, g = weights(held, 2, ref)
        np.testing.assert_array_equal(y, [1, 0, 1, 0])
        np.testing.assert_allclose(w, [1, 0, 4 / 3, 4 / 3])
        self.assertAlmostEqual(g, 0.75)
        with self.assertRaises(ValueError):
            weights(held, 6, ref)
        with self.assertRaises(ValueError):
            weights(held, 5, ref.assign(event=0))

    def test_uncertainty(self):
        study = pd.DataFrame({"arm": np.repeat([0, 1], 11), "row": np.arange(22)})
        fold = split(study)
        group = 2 * fold + study.arm.to_numpy()
        for sample in bootstrap(study, n=25):
            np.testing.assert_array_equal(
                np.bincount(group[sample]), np.bincount(group)
            )

    def test_interaction(self):
        x = rr("0.73 (0.59-0.85)")
        y = rr("1.05(0.69-1.42)")
        a, b, c, p = combine(x, y)
        np.testing.assert_allclose(combine(y, x), [1 / a, 1 / c, 1 / b, p])
        np.testing.assert_allclose(
            holm([0.35, 0.03, 0.002, 0.04]), [0.35, 0.09, 0.008, 0.09]
        )
        with self.assertRaises(ValueError):
            rr("0.85 (0.55-0.76)")

    def test_order_only(self):
        # Exhaust every assignment of four moderate or severe events to two people.
        possible = {}
        for sequence in product([0, 1], repeat=4):
            for k in range(1, 4):
                first_admitted = int(any(sequence[:k])) + int(any(sequence[k:]))
                key = (4, sum(sequence), 2, first_admitted)
                remaining = sequence[1:k] + sequence[k + 1 :]
                possible.setdefault(key, []).append(remaining.count(0))
        for key, values in possible.items():
            self.assertEqual(repeat_moderate(*key), (min(values), max(values)))
        with self.assertRaises(ValueError):
            repeat_moderate(7, 5, 5, 2)

    def test_checks(self):
        x = frozen()
        self.assertEqual(len(x), 84)
        self.assertTrue((x.risk365 <= x.risk700).all())
        d = pd.read_csv(HERE / "counts.csv")
        for _, v in d.groupby("endpoint"):
            self.assertAlmostEqual(
                v.difference_per100.iloc[0], v.difference_per100.iloc[1:].sum()
            )

    def test_decoder(self):
        x = alternatives(np.array([1, 750]), np.array([0.6, 0.1]), np.ones(2), 0.5)
        self.assertAlmostEqual(x["fractional"]["risk700"], 0.3)
        self.assertAlmostEqual(x["prevalence"]["risk700"], 0.5)


if __name__ == "__main__":
    unittest.main()
