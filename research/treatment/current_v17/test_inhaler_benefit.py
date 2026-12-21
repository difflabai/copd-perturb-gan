"""Validate counts, missing overlap and the switch formula independently."""

import unittest

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from inhaler_benefit import archived, kronos, rounding, trial
from inhaler_benefit_inputs import frozen, validate
from inhaler_benefit_math import (
    Trial,
    bounds,
    certify,
    compatible,
    extremes,
    first_switch,
    interval,
)


def independent(v, pair, responses, cap, sign):
    # 3 states: recorded event, safety without event, no safety record.
    # 2 response states for every assigned arm and every received category.
    n = len(v.event)
    ix = np.arange(n * (2 * n + 1) * 2).reshape(n, 2 * n + 1, 2)
    rows = []
    low = []
    high = []

    def add(index, value):
        a = np.zeros(ix.size)
        a[index] = 1
        rows.append(a)
        low.append(value)
        high.append(value)

    for j in range(n):
        add(ix[j], v.assigned[j])
        add(ix[:, j], v.event[j])
        add(ix[:, n + j], v.safety[j] - v.event[j])
    a, b = pair
    for k, x in zip(pair, responses, strict=True):
        add(ix[k, :, 1], x)
    move = np.zeros(ix.shape)
    for k in range(n):
        move[k, : 2 * n] = np.repeat((np.arange(2 * n) % n != k)[:, None], 2, axis=1)
    rows.append(move.ravel())
    low.append(0)
    high.append(sum(v.assigned) if cap is None else cap)
    c = np.zeros(ix.shape)
    c[a, n:, 1] = v.assigned[b]
    c[b, n:, 1] = -v.assigned[a]
    fit = milp(
        sign * c.ravel(),
        bounds=Bounds(0, np.inf),
        integrality=1,
        constraints=LinearConstraint(np.asarray(rows), low, high),
        options={"mip_rel_gap": 0.0},
    )
    if not fit.success:
        raise AssertionError(fit.message)
    return sign * fit.fun * 100 / (v.assigned[a] * v.assigned[b])


class MarginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t = frozen()
        cls.e = t[t.trial.eq("ETHOS")]
        cls.q = trial(cls.e, "confirmed")
        cls.k = t[t.trial.eq("KRONOS")].reset_index(drop=True)

    def test_headers(self):
        self.assertEqual(
            (sum(self.q.event), sum(self.q.safety), sum(self.q.assigned)),
            (155, 8529, 8588),
        )
        r = frozen()
        r.loc[0, "safety"] += 1
        with self.assertRaises(ValueError):
            validate(r)

    def test_switched(self):
        a = self.q
        self.assertEqual(a.radius(0, 13), 13)
        self.assertEqual(a.radius(0, 14), 13)
        self.assertEqual(a.radius(0, 15), 14)
        self.assertEqual(a.radius(0, None), 112)
        self.assertEqual(first_switch(a, (0, 2), (1068, 893), 5), 25)
        self.assertIsNone(first_switch(a, (0, 2), (1068, 893), 0))
        self.assertEqual(first_switch(a, (0, 2), (1097, 956), 0), 171)

    def test_integer_proof(self):
        for v, x in [
            (self.q, (1068, 893)),
            (trial(self.e, "serious_confirmed"), (1097, 956)),
        ]:
            for cap in (0, 13, 14, 24, 25, 50, None):
                answer = extremes(v, (0, 2), x, cap)
                for key, sign in [("low", 1), ("high", -1)]:
                    self.assertAlmostEqual(
                        answer[key], independent(v, (0, 2), x, cap, sign), places=8
                    )

    def test_sparse(self):
        for v in [
            Trial((11, 13, 12), (10, 13, 11), (1, 4, 0)),
            Trial((15, 11), (12, 10), (0, 0)),
            Trial((10, 12), (10, 12), (2, 2)),
        ]:
            for cap in (0, 1, 3, 10):
                a = extremes(v, (0, 1), (6, 5), cap)
                b = extremes(v, (1, 0), (5, 6), cap)
                self.assertAlmostEqual(a["low"], -b["high"])
                self.assertAlmostEqual(a["low"], independent(v, (0, 1), (6, 5), cap, 1))

    def test_bad_link(self):
        _, x, y = self.q.witness(0, 25)
        with self.assertRaises(ValueError):
            certify(self.q, 0, 0, x, y)
        x[0, 1] += 1
        with self.assertRaises(ValueError):
            certify(self.q, 0, 25, x, y)

    def test_unusable_counts(self):
        for e in [(1, -1), (1, 5), (1, 2.0)]:
            with self.assertRaises(ValueError):
                Trial((4, 4), (3, 4), e)
        with self.assertRaises(ValueError):
            self.q.radius(1, -1)
        with self.assertRaises(ValueError):
            extremes(self.q, (0, 0), (1, 1), 0)
        with self.assertRaises(ValueError):
            extremes(self.q, (0, 2), (5000, 1), 0)
        with self.assertRaises(ValueError):
            extremes(self.q, (0, 2), (2000, 2143), 0)

    def test_added_responses(self):
        r = bounds(self.q, (0, 2), (1068, 893), None)
        self.assertEqual(
            (r["more_active_harms"], r["more_control_responses"]), (15, 15)
        )
        self.assertGreater(bounds(self.q, (0, 2), (1068, 893), None, (0, 14))["low"], 0)
        self.assertLess(bounds(self.q, (0, 2), (1068, 893), None, (0, 15))["low"], 0)
        self.assertEqual(
            bounds(self.q, (0, 2), (1068, 893), None, (38, 47))["max_a"], 1106
        )

    def test_precision(self):
        self.assertEqual(compatible(639, 497), [])
        self.assertEqual(compatible(625, 437), [273])
        self.assertEqual(compatible(2000, 1), [1, 2])
        self.assertEqual(compatible(2000, 1000), [1999, 2000])
        self.assertEqual(kronos(self.k)["largest_total"], 1217)
        self.assertEqual(len(rounding(self.k)), 3)

    def test_propagation(self):
        self.assertEqual(
            interval(0, 100, 0, 100, 100, 100),
            {"outer_low": -100.0, "outer_high": 100.0},
        )
        r = bounds(self.q, (0, 2), (1068, 893))
        self.assertLess(r["outer_low"], 0)
        self.assertGreater(r["low"], 0)
        self.assertLess(bounds(self.q, (0, 2), (1097, 956))["low"], 0)

    def test_replay(self):
        s, c, k = archived()
        self.assertEqual((len(s), len(c)), (32, 36))
        self.assertEqual(k["confirmed"], "unknown")
        for _, q in c.groupby("grade"):
            self.assertTrue(q.low.is_monotonic_decreasing)
            self.assertTrue(q.high.is_monotonic_increasing)


if __name__ == "__main__":
    unittest.main()
