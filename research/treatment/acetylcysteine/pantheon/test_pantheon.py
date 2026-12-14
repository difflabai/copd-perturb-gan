"""Check the algebra, censoring bounds, scale and risk tables without patient data."""

import csv
import math
import unittest
from itertools import combinations

from counts import interval
from pantheon import ARM, FOLDER, RISK, TICKS, N, aggregate, coordinate


def records(events):
    return [
        {
            "day": 75,
            "arm": a,
            "event": k,
            "risk": sum(i >= k for i in counts) / len(counts),
            "low": sum(i >= k for i in counts) / len(counts),
            "high": sum(i >= k for i in counts) / len(counts),
        }
        for a, counts in zip(ARM, events, strict=True)
        for k in range(1, 4)
    ]


class Recurrence(unittest.TestCase):
    def test_capped_mean_is_a_sum(self):
        x = [[0, 1, 2, 3, 4], [0, 2, 2, 4, 10]]
        a = aggregate(records(x))[0]
        for arm, c in zip(ARM, x, strict=True):
            self.assertAlmostEqual(
                a["capped_" + arm], 100 * sum(min(3, t) for t in c) / len(c)
            )
        self.assertAlmostEqual(a["first_gap"], 0)
        self.assertAlmostEqual(a["later_fraction"], 1)
        self.assertAlmostEqual(a["later_minus_first_min"], a["later_minus_first_max"])

    def test_fraction_not_a_probability(self):
        a = aggregate(records([[1, 1], [0, 3]]))[0]
        self.assertGreater(a["later_fraction"], 1.0)
        self.assertIsNone(aggregate(records([[0, 3], [1, 1]]))[0]["later_fraction"])

    def test_ordinary_km_every_timing_of_loss(self):
        tested = 0
        for n in range(2, 10):
            for r in range(1, n):
                for e in range(n - r + 1):
                    for order in combinations(range(n, r, -1), e):
                        q = math.prod((x - 1) / x for x in order)
                        l, h = interval(n, r, (1.0, 1.0), (q, q))
                        self.assertLessEqual(l, e)
                        self.assertGreaterEqual(h, e)
                        tested += 1
        self.assertGreater(tested, 900)

    def test_risk_set_disallows_large_drop(self):
        with self.assertRaises(ValueError):
            interval(100, 90, (1, 1), (0.7, 0.75))
        with self.assertRaises(ValueError):
            interval(100, 50, (0.6, 0.7), (0.72, 0.75))

    def test_nested_milestones(self):
        rows = records([[1, 1], [0, 2]])
        rows[3]["risk"] = rows[3]["low"] = 0
        with self.assertRaises(ValueError):
            aggregate(rows)
        with self.assertRaises(ValueError):
            aggregate(rows + rows)
        for a in ARM:
            for j in range(len(TICKS)):
                ns = [q[j] for q in RISK[a]]
                self.assertEqual(ns, sorted(ns))
                self.assertLessEqual(max(ns), N)

    def test_tickwise_interpolation(self):
        x = [0, 32, 90, 181, 270, 360]
        self.assertEqual(coordinate(x, 60), 61)
        self.assertEqual(coordinate(x, 361), 361)
        for t, a in zip(TICKS, x, strict=True):
            self.assertEqual(coordinate(x, t), a)

    def test_archived_vector_and_render(self):
        with (FOLDER / "raster.csv").open() as handle:
            r = list(csv.DictReader(handle))
        self.assertEqual(len(r), 30)
        latest = [x for x in r if int(x["day"]) == 360]
        self.assertEqual(len(latest), 6)
        self.assertTrue(all(float(x["absolute_error"]) < 0.001 for x in latest))
        self.assertTrue(all(x["within"] == "True" for x in r if x["pixels"] != "0"))

    def test_daily_sensitivity(self):
        with (FOLDER / "sensitivity.csv").open() as handle:
            r = list(csv.DictReader(handle))
        self.assertEqual([int(x["day"]) for x in r], list(range(270, 361)))
        self.assertTrue(all(float(x["later_minus_first_min"]) > 0 for x in r))
