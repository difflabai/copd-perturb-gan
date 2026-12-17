"""Offline mathematical and source consistency tests."""

import math
import unittest

from analysis_core import Z, average, read, study


class Checks(unittest.TestCase):
    def test_two_study_formula(self):
        a = study("one", "x", "dose", 1, 1 - Z, 1 + Z)
        b = study("two", "x", "dose", 5, 5 - Z, 5 + Z)
        result = average("x", [a, b])
        self.assertAlmostEqual(result["common"], 3)
        self.assertAlmostEqual(result["common_high"], 3 + Z / math.sqrt(2))
        self.assertAlmostEqual(result["tau_squared"], 7)
        self.assertAlmostEqual(result["varying_high"], 3 + 2 * 12.706204736, places=6)
        with self.assertRaises(ValueError):
            average("x", [a, a])
        with self.assertRaises(ValueError):
            average("x", [a, {**b, "strength": "other"}])

    def test_on_log_scale(self):
        a = study("one", "x", "dose", 0.5, 0.25, 1.0, "ratio")
        b = study("two", "x", "dose", 2.0, 1.0, 4.0, "ratio")
        result = average("x", [a, b])
        self.assertAlmostEqual(result["common"], 1)
        self.assertAlmostEqual(result["first_vs_second"], 0.25)
        self.assertAlmostEqual(result["common_high"] * result["common_low"], 1.0)

    def test_results(self):
        output = read("combined.csv")
        for r in output:
            group = [
                {
                    **s,
                    "analysis_value": float(s["analysis_value"]),
                    "standard_error": float(s["standard_error"]),
                }
                for s in read("effects.csv")
                if s["outcome"] == r["outcome"] and s["strength"] == r["strength"]
            ]
            result = average(r["outcome"], group)
            for field in (
                "common",
                "common_high",
                "common_low",
                "varying",
                "varying_high",
                "varying_low",
                "tau_squared",
                "q",
            ):
                self.assertTrue(
                    math.isclose(
                        result[field], float(r[field]), abs_tol=3e-6, rel_tol=1e-6
                    )
                )
        self.assertEqual(len(read("picks.csv")), 33)

    def test_counts(self):
        active, placebo = read("serious.csv")
        self.assertEqual(
            (int(active["people_affected"]), int(placebo["people_affected"])), (96, 97)
        )
        self.assertEqual((int(active["events"]), int(placebo["events"])), (155, 187))
        self.assertLess(
            float(active["events_per_100"]), float(placebo["events_per_100"])
        )
        self.assertGreater(
            float(active["people_per_100"]), float(placebo["people_per_100"])
        )
        self.assertEqual(
            [int(r["people"]) for r in read("statcope.csv")[:2]], [430, 447]
        )


if __name__ == "__main__":
    unittest.main()
