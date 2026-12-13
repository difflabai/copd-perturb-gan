"""Tests for the family split, choice rule, examples and ranking information."""

import json
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

# isort: off
from membership import ELIGIBLE, ROLES, TASKS, assign, panel
from fitness import (
    Batch,
    compare,
    held,
    inputs,
    judge,
    rewards,
    ridge,
    source_reward,
    sources,
    initial,
)
from choose import EARLY, tag
from controller import identity
from feedback_train import tensor_hash
from propose import SEEDS


def fake(d="A", y=None, fp=None):
    v = np.ones((6, 15))
    v[:, 0] = np.arange(6)
    return Batch(
        d, np.arange(6), np.arange(6).astype(str), v, np.eye(6) if fp is None else fp, y
    )


class Splits(unittest.TestCase):
    def test_sizes(self):
        for d in TASKS:
            rows = panel(d)
            self.assertEqual(sum(rows.role == "target"), ELIGIBLE[d])
            self.assertTrue(rows.use.all())
            self.assertFalse((rows.any_rna | rows.tau).any())
            self.assertEqual(rows.groupby("group").role.nunique().max(), 1)
            for r in ROLES:
                self.assertEqual(set(rows.study[rows.role == r]), set(TASKS) - {d})
            self.assertIsNone(held(d).y)

    def test_blocked_outcomes(self):
        for d in TASKS:
            with self.assertRaisesRegex(ValueError, "forbidden"):
                source_reward(d, d, [])
        with self.assertRaisesRegex(ValueError, "source"):
            judge([fake(y=np.ones(6)), fake("B")], np.ones(16))

    def test_source_loading(self):
        import fitness

        paths = []
        read0 = fitness.read

        def trace(p, **kw):
            if p.name == "measured.csv":
                paths.append(p)
            return read0(p, **kw)

        with patch.object(fitness, "read", side_effect=trace):
            sources("osteo", "full")
            held("osteo")
        self.assertEqual(len(paths), 4)
        self.assertFalse(
            any(str(p).startswith(str(fitness.place("osteo"))) for p in paths)
        )

    def test_splits_invariant_to_order(self):
        from membership import read, HERE

        t = read(HERE / "membership.csv").sample(frac=1, random_state=51)
        for d in TASKS:
            np.testing.assert_array_equal(t[d], assign(t, d))


class Selection(unittest.TestCase):
    def test_zero_state_rebuilds_spread(self):
        x = np.random.default_rng(13).uniform(-1, 1, (6, 15))
        x[:, 13] = x[:, :11].std(1)
        a = inputs(x, np.ones(6), "no_state")
        x[:, [8, 10, 14]] = 0.25
        x[:, 13] = x[:, :11].std(1)
        b = inputs(x, np.ones(6), "no_state")
        np.testing.assert_array_equal(a, b)
        self.assertEqual(a[:, [8, 10]].sum(), 0)

    def test_zero_early(self):
        a = inputs(np.zeros((6, 15)), np.ones(6), "no_early")
        self.assertEqual(a.sum(), 0)

    def test_ties_and_similarity(self):
        w = np.zeros(16)
        fp = np.eye(6)
        fp[0, 4] = fp[4, 0] = 0.9
        p = fake(fp=fp)
        np.testing.assert_array_equal(p.order(w), np.arange(5))
        w[-1] = 1
        np.testing.assert_array_equal(p.order(w), [0, 4, 1, 2, 3])
        w[-1] = -1
        np.testing.assert_array_equal(p.order(w), [0, 1, 2, 3, 5])

    def test_unknown_and_warning(self):
        f = pd.DataFrame(
            {
                "outcome": ["pass", "fail", "unknown", "fail"],
                "warning": [False, False, False, True],
            }
        )
        np.testing.assert_array_equal(rewards(f), [1, 0, 0, -1])
        f.loc[0, "warning"] = True
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            rewards(f)

    def test_ranking(self):
        good = np.array([0, -1, 0, 0, 1, 1])
        a = [fake("X", good), fake("Y", good)]
        plus = np.eye(16)[0]
        rows, order, n = compare(a, [-plus, plus, plus])
        self.assertEqual(n, 2)
        self.assertEqual(order, [1, 2, 0])
        self.assertEqual([r["net"] for r in rows], [-2, 4, 4])
        self.assertEqual(rows[1]["net5"], 2)
        self.assertEqual(ridge(a)[-1], 0)
        self.assertGreater(ridge(a)[0], 0)

    def test_controller_inputs(self):
        from membership import HERE

        saved = HERE / "examples.json"
        if not saved.exists():
            self.skipTest("Run reproduction first")
        for seed in SEEDS:
            x, ix, *_ = initial(sources("osteo", "full")["initial"], seed)
            prev = np.array(json.loads(saved.read_text())[str(seed)])
            self.assertEqual(
                identity("osteo", seed, x[ix])["examples_sha256"], tensor_hash(prev)
            )
            np.testing.assert_array_equal(x[ix], prev)
        self.assertNotEqual(tag(EARLY, 22), tag(EARLY, 251))


if __name__ == "__main__":
    unittest.main()
