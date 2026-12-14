"""Synthetic controls for the policy generator and stage separation."""

import unittest
from dataclasses import replace

import numpy as np
import pandas as pd

from controllers import best, evaluate, greedy, summarize, supervised
from forecast import MAIN, OBS, STATE
from preferences import BASIC, Pool, coordinates, split
from propose import DIM, DRAW, KEEP, SEEDS, gaussian, propose


def candidates():
    x = np.zeros((14, DIM - 1))
    x[:, 0] = np.arange(14, 0, -1) / 20
    ids = np.array([f"C{i:02d}" for i in range(14)])
    fp = np.eye(14)
    fp[0, 1] = fp[1, 0] = 1
    return Pool(ids, x, fp, np.ones(14) * 0.3, np.arange(14) / 100, 0.05)


class TestStages(unittest.TestCase):
    def test_prevent_leak(self):
        ids = [f"drug{i:02d}" for i in range(40)]
        a = pd.DataFrame(
            {
                "key": ids,
                "family": [f"g{i // 2}" for i in range(40)],
                "test": np.arange(40) >= 36,
            }
        )
        parts = split(a)
        groups = [set(a.family.iloc[k]) for k in parts.values()]
        self.assertEqual(sum(map(len, groups)), 20)
        self.assertEqual(len(set.union(*groups)), 20)
        a.loc[35, "test"] = True
        with self.assertRaises(ValueError):
            split(a)

    def test_no_reserved_evaluation(self):
        x = replace(candidates(), y=None)
        with self.assertRaises(ValueError):
            evaluate(x, np.zeros(DIM))
        with self.assertRaises(ValueError):
            supervised(x)
        self.assertEqual(greedy(x, np.zeros(DIM)).tolist(), list(range(10)))

    def test_control(self):
        p = candidates()
        p.x[:, BASIC.index(OBS)] = 0.47
        p.x[:, BASIC.index(MAIN)] = 0.8
        a = p.version("observed")
        b = p.version("zero")
        np.testing.assert_array_equal(
            a.x[:, BASIC.index(MAIN)], p.x[:, BASIC.index(OBS)]
        )
        np.testing.assert_array_equal(a.x[:, BASIC.index(STATE)], p.measured)
        self.assertTrue(
            (b.x[:, [BASIC.index(STATE), BASIC.index(MAIN), -1]] == 0).all()
        )
        self.assertTrue((p.x[:, BASIC.index(MAIN)] == 0.8).all())
        np.testing.assert_allclose(a.x[:, -2], a.x[:, :11].std(axis=1))

    def test_feature_order(self):
        pred = {k: np.array([0.1, 0.3]) for k in BASIC}
        pred[MAIN] = np.zeros(2)
        v = coordinates(
            pred,
            np.array([[0.1], [0.3]]),
            np.ones((2, 6)),
            np.array([0.11, 0.20, 0.15, 0.10, 0.13, 0.10]),
            0.1,
        )
        np.testing.assert_allclose(v[:, 12], [0.8, 0.8])
        np.testing.assert_allclose(v[:, 0], 0)
        np.testing.assert_allclose(v[:, -1], np.tanh([1, 3]))

    def test_missing_label(self):
        with self.assertRaises(ValueError):
            replace(candidates(), y=np.full(14, np.nan))


class TestSelection(unittest.TestCase):
    def test_count_and_ties(self):
        p = candidates()
        row = evaluate(p, np.zeros(16))
        self.assertEqual(row["hits"], 4)
        self.assertEqual(len(set(row["selected"].split())), 10)
        self.assertEqual(
            best({10: row, 3: row, 1: dict(row, hits=0, average=2.0)}), [3, 10, 1]
        )

    def test_recompute_diversity(self):
        p = candidates()
        w = np.eye(16)[0]
        self.assertEqual(greedy(p, w).tolist()[:2], [0, 1])
        w[-1] = -1
        self.assertEqual(greedy(p, w).tolist()[:2], [0, 2])
        w[-1] = 1
        self.assertEqual(greedy(p, w).tolist()[:2], [0, 1])
        self.assertEqual(len(set(greedy(p, w))), 10)

    def test_learned_direction(self):
        p = candidates()
        x = supervised(p)
        self.assertLess(x[0], 0)
        self.assertEqual(x[-1], 0)
        self.assertEqual(greedy(p, x)[0], 13)

    def test_gaussian_control(self):
        a = np.ones((20, 16)) * 0.125
        b = gaussian(a, 22)
        self.assertTrue(np.all(b == 0.125))
        q = candidates()
        stats = summarize(b, {i: evaluate(q, w) for i, w in enumerate(b)}, a)
        self.assertEqual(stats["distinct_sets"], 1)
        self.assertEqual(stats["mean_overlap"], 10)
        self.assertEqual(stats["minimum_distance_to_elite"], 0)

    def test_actual_generator(self):
        inputs = np.random.default_rng(352).uniform(-1, 1, (KEEP[0], DIM))
        a = propose(inputs, SEEDS[0], (1, 4))
        b = propose(inputs, SEEDS[0], (4,))
        np.testing.assert_array_equal(a[4], b[4])
        self.assertEqual(a[4].shape, (DRAW, DIM))
        self.assertTrue((np.abs(a[4]) <= 1).all())
        with self.assertRaises(ValueError):
            propose(inputs[:2], 22, (1,))
