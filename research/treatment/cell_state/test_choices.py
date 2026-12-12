import itertools
import unittest

import numpy as np
import pandas as pd

from decision import HERE, chance, validate, zero_hits


class Tests(unittest.TestCase):
    def test_uniform_without_replacement(self):
        q = [0, 0, 0, 0, 0.5, 0.5, 1]
        for k in range(1, len(q) + 1):
            brute = np.mean(
                [np.prod(1 - np.array(a)) for a in itertools.combinations(q, k)]
            )
            self.assertAlmostEqual(zero_hits(q, k), brute)
        for q in ([0, 0], [1.1] * 5, [float("nan")] * 8):
            with self.assertRaises(ValueError):
                zero_hits(q)

    def test_missing(self):
        t = pd.DataFrame(
            {
                "key": list("abcdef"),
                "label": [0] * 5 + [1],
                "n_pass": [0] * 5 + [2],
                "available": [3, 3, 3, 3, 1, 3],
            }
        )
        a, b = chance("alz", t).itertuples()
        self.assertEqual(a.unresolved, 1)
        self.assertAlmostEqual(a.p_zero, 1 / 6)
        self.assertAlmostEqual(b.p_zero, 0)

    def test_hit_at_other_dose(self):
        d = pd.DataFrame(
            {
                "key": list("abcde"),
                "label": [1, 0, 0, 0, 0],
                "seen_z05": [0] * 5,
                "seen_z5": [2, 0, 0, 0, 0],
            }
        )
        z = chance("copd", d)
        self.assertEqual(z.p_zero.tolist(), [0.5, 0.5])

    def test_display(self):
        slots = pd.read_csv(HERE / "slots.csv")
        perf = pd.read_csv(HERE / "performance.csv")
        validate(slots, perf)
        for bad in [
            slots.iloc[1:],
            slots.assign(rank=1),
            slots.assign(slot=2),
            slots.assign(family="A", slot=1),
        ]:
            with self.assertRaises(ValueError):
                validate(bad, perf)
