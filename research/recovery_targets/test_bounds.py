"""Check sharp bounds by enumerating individual death assignments in a small cohort."""

import itertools
import unittest

from evaluate import feasible_counts, interval, union_bounds


class BoundsTest(unittest.TestCase):
    def test_every_linkage(self):
        for high, low, outside in [
            ((1, 3), (0, 2), 1),
            ((0, 1), (2, 2), 0),
            ((1, 2), (1, 2), 4),
        ]:
            eh, nh = high
            el, nl = low
            n = nh + nl + outside
            admissions = set(range(eh)) | set(range(nh, nh + el))
            for deaths in range(n + 1):
                direct = set()
                all_counts = set()
                for ids in itertools.combinations(range(n), deaths):
                    union = admissions | set(ids)
                    direct.add(
                        (
                            sum(i < nh for i in union),
                            sum(nh <= i < nh + nl for i in union),
                        )
                    )
                    all_counts.add(len(union))
                self.assertEqual(
                    direct, set(feasible_counts(high, low, outside, deaths))
                )
                self.assertEqual(
                    (min(all_counts), max(all_counts)),
                    union_bounds(len(admissions), deaths, n),
                )

    def test_interval_edges(self):
        self.assertEqual(interval(0, 12, 4)[0], 0)
        self.assertEqual(interval(12, 12, 4)[1], 1)


if __name__ == "__main__":
    unittest.main()
