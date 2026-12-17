"""Check the possible score difference by enumerating all small completions."""

import unittest
from itertools import product

from priorities import FALL, MIX, OPEN, bounds, index


class Decisions(unittest.TestCase):
    def test_full_range(self):
        a = set(range(10))
        for common in (10, 9, 8, 6):
            b = set(range(10 - common, 20 - common))
            state = {k: [MIX, FALL, OPEN][k % 3] for k in a | b}
            items = [k for k in sorted(a | b) if state[k] != FALL]
            block, left, right = bounds(a, b, state)
            possible = set()
            for bits in product((0, 1), repeat=len(items)):
                passed = {k for k, v in zip(items, bits) if v}
                possible.add(len(a & passed) - len(b & passed))
            self.assertEqual(
                possible, set(range(block["minimum"], block["maximum"] + 1))
            )
            self.assertEqual(left, (a - b) & set(items))
            self.assertEqual(right, (b - a) & set(items))
            self.assertEqual(block["shared_open"], len(set(items) & a & b))
            self.assertEqual(block["known_misses"], len((a ^ b) - set(items)))

    def test_one_changed(self):
        a, b = list(range(10)), list(range(1, 11))
        state = dict.fromkeys(range(11), OPEN)
        self.assertEqual(bounds(a, b, state)[1:], ({0}, {10}))
        state[0] = FALL
        self.assertEqual(bounds(a, b, state)[1:], (set(), {10}))
        state[10] = MIX
        self.assertEqual(bounds(a, b, state)[1:], (set(), {10}))

    def test_incomplete_or_duplicated(self):
        a = list(range(10))
        for b, state in [
            (a[:-1] + [0], dict.fromkeys(a, OPEN)),
            (a, dict.fromkeys(a[:-1], OPEN)),
            (a, dict.fromkeys(a, "unknown")),
            (a + [9], dict.fromkeys(a, OPEN)),
        ]:
            with self.assertRaises(ValueError):
                bounds(a, b, state)
        row = {"disease": "COPD", "key": "X"}
        with self.assertRaises(ValueError):
            index([row, row])
        self.assertEqual(len(index([row, dict(row, disease="Osteoporosis")])), 2)


if __name__ == "__main__":
    unittest.main()
