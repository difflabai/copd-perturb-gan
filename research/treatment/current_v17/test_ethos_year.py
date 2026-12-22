"""Check the thresholds against integer tables built directly from the reports."""

import unittest
from fractions import Fraction

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from ethos_year import run, threshold
from ethos_year_inputs import exposure, inputs, validate


def optimize(t, k, week, event, groups=None, sign=1, goal=None):
    # Person counts by assigned, safety, case, responder. Every efficacy
    # participant belongs to safety, not necessarily in the same column.
    ix = np.arange(64).reshape(4, 4, 2, 2)
    rows = []
    lower = []
    upper = []

    def mask(i):
        a = np.zeros(ix.size)
        a[i] = 1
        return a

    def add(a, lo, hi):
        rows.append(a)
        lower.append(lo)
        upper.append(hi)

    field = {
        (24, "confirmed"): "confirmed",
        (24, "serious"): "serious_confirmed",
        (52, "confirmed"): "full_confirmed",
        (52, "serious"): "full_serious_confirmed",
    }[(week, event)]
    responses = t.responders if week == 24 else t.responders_52
    moves = np.zeros(ix.size)
    for j in range(4):
        add(mask(ix[j]), t.mitt[j], t.treated[j])
        add(mask(ix[:, j]), t.safety[j], t.safety[j])
        add(mask(ix[:, j, 1, :]), t[field][j], t[field][j])
        add(mask(ix[j, :, :, 1]), responses[j], responses[j])
        moves[ix[j, np.arange(4) != j]] = 1
    if groups == "same":
        add(moves, 0, 0)
    n = int(t.started[k])
    m = int(t.started[2])
    diff = m * mask(ix[k, :, 0, 1]) - n * mask(ix[2, :, 0, 1])
    if goal is not None:
        # No assumption on overlap in either group, unlike the formula.
        add(diff, -np.inf, goal * n * m // 100)
    sol = milp(
        moves if goal is not None else sign * diff,
        integrality=1,
        bounds=Bounds(0, np.inf),
        constraints=LinearConstraint(np.array(rows), lower, upper),
        options={"mip_rel_gap": 0.0},
    )
    if sol.status == 2 and goal is not None:
        return None
    if not sol.success:
        raise AssertionError(sol.message)
    x = np.rint(sol.x)
    v = rows @ x
    if (
        (x < 0).any()
        or (v < lower).any()
        or (v > upper).any()
        or not np.allclose(x, sol.x, rtol=0, atol=1e-6)
    ):
        raise AssertionError("Not an integer witness")
    return int(moves @ x) if goal is not None else float(100 * (diff @ x) / (n * m))


class TestYear(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = inputs()
        cls.results = run()

    def test_distinct(self):
        t = self.t
        self.assertEqual(t.in_both_windows.tolist(), [1, 3, 3, 6])
        self.assertEqual(t.only_after_24.tolist(), [47, 35, 19, 53])
        self.assertEqual(t.full_confirmed.sum(), 309)
        self.assertEqual(
            t.full_confirmed.sum(), t.confirmed.sum() + t.only_after_24.sum()
        )

    def test_invalid(self):
        for field, value in [
            ("treated", 2157),
            ("mitt", 2121),
            ("after_24", 0),
            ("after_24", 123),
            ("responders_52", 940),
            ("tenths_52", 443),
            ("responders_52", 937.2),
        ]:
            t = self.t.copy()
            if isinstance(value, float):
                t[field] = t[field].astype(float)
            t.loc[0, field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate(t)
        with self.assertRaises(ValueError):
            validate(self.t.iloc[::-1])

    def test_two_counts(self):
        for goal in [0, 5]:
            for y in range(310):
                x = threshold((937, 766), (2157, 2143), goal, y)
                for i in (x - 1, x):
                    gap = 100 * (Fraction(937 - i, 2157) - Fraction(766 - y, 2143))
                    self.assertEqual(gap > goal, i < x)
        self.assertEqual(threshold((937, 766), (2157, 2143), 0), 166)
        self.assertEqual(threshold((937, 766), (2157, 2143), 5), 59)
        self.assertEqual(threshold((6, 5), (20, 20), 5), 0)
        with self.assertRaises(ValueError):
            threshold((6, 5), (20, 20), 5, 6)

    def test_extremes(self):
        for r in self.results["bounds"].itertuples():
            for sign, target in [(1, r.low), (-1, r.high)]:
                with self.subTest(row=r.Index, sign=sign):
                    got = optimize(
                        self.t,
                        0 if r.triple == "BGF320" else 1,
                        r.week,
                        r.event,
                        r.groups,
                        sign,
                    )
                    self.assertAlmostEqual(got, target, places=10)

    def test_minimum_changes(self):
        for r in self.results["thresholds"].itertuples():
            with self.subTest(row=r.Index):
                got = optimize(
                    self.t,
                    0 if r.triple == "BGF320" else 1,
                    r.week,
                    r.event,
                    goal=r.goal_per_100,
                )
                self.assertEqual(got, int(r.min_changes) if r.possible else None)
        self.assertEqual(self.results["thresholds"].min_changes.iloc[4], 140)
        self.assertEqual(self.results["thresholds"].min_changes.iloc[1], 26)

    def test_exposure(self):
        e = exposure(self.t)
        self.assertEqual(e.events.tolist(), [93, 78, 51])
        self.assertAlmostEqual(e.person_years[0] / e.person_years[2], 1.0708, places=4)
        self.assertEqual(e.events_per_1000_py.tolist(), [49.1, 41.3, 28.8])
        t = self.t.copy()
        t.loc[0, "in_both_windows"] = 4
        with self.assertRaises(ValueError):
            exposure(t)

    def test_measured(self):
        main = (
            self.results["rates"]
            .query("triple=='BGF320' and week==52")
            .set_index("outcome")
        )
        self.assertAlmostEqual(main.loc["response", "gap"], 7.67317, places=5)
        self.assertAlmostEqual(main.loc["confirmed", "gap"], 1.93894, places=5)
        self.assertAlmostEqual(main.loc["serious", "gap"], 1.66743, places=5)
        self.assertEqual(main.with_total.tolist(), [2119, 2144, 2144])


if __name__ == "__main__":
    unittest.main()
