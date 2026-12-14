"""Check vectorization, source randomization and dependency on generated inputs."""

import unittest
from dataclasses import replace

import numpy as np
import pandas as pd

from fitness import compare
from robustness import modify, orders, ranks, shuffle_blocks
from stability_yield import resolve
from test_feedback import fake


class Repeated(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(816)
        self.a = replace(
            fake("x", np.array([-1, -1, 0, 0, 1, 1])),
            x=self.rng.normal(size=(6, 15)),
            fp=self.rng.random((6, 6)),
        )
        self.b = replace(
            fake("y", np.array([0, 1, -1, -1, 0, 1])), x=self.rng.normal(size=(6, 15))
        )

    def test_vectorized(self):
        w = self.rng.normal(size=(5, 27, 16))
        w[0] = 0
        z = ranks([self.a, self.b], w, None)
        for i, v in enumerate(w):
            np.testing.assert_array_equal(z[i], compare([self.a, self.b], v)[1])
            np.testing.assert_array_equal(
                orders(self.a, v), [self.a.order(r) for r in v]
            )
        with self.assertRaises(ValueError):
            ranks([self.a, replace(self.b, y=None)], w, None)

    def test_no_echo_in_spread(self):
        v = modify(self.a, "no_neural")
        np.testing.assert_array_equal(v.x[:, 3:11], 0)
        np.testing.assert_allclose(v.x[:, 13], self.a.x[:, :3].std(1))
        np.testing.assert_array_equal(v.x[:, 14], self.a.x[:, 14])
        np.testing.assert_array_equal(modify(self.a, "no_initial").x[:, 14], 0)

    def test_blocks(self):
        for _ in range(12):
            y = shuffle_blocks("ABBCDD", np.arange(6), self.rng)
            self.assertEqual({y[0], y[3]}, {0, 3})
            self.assertEqual({tuple(y[1:3]), tuple(y[4:6])}, {(1, 2), (4, 5)})

    def test_standalone_yield(self):
        q = pd.DataFrame(
            {
                "outcome": ["pass", "fail", "unknown", "pass", "fail"],
                "group": [1, 2, 3, 1, 5],
                "warning": [False, True, False, False, False],
                "reward": [1, -1, 0, 1, 0],
            }
        )
        self.assertEqual(
            resolve(q, list(range(5))),
            {"hits": 2, "families": 1, "warnings": 1, "unknown": 1, "net": 1},
        )
        with self.assertRaises(ValueError):
            resolve(q, [0, 1, 2, 3, 3])


if __name__ == "__main__":
    unittest.main()
