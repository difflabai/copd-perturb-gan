"""Regression checks on the response-only refit, paired comparisons and test overlap."""

import json
import unittest
from collections import Counter
from itertools import combinations, product

import numpy as np
import pandas as pd

from common import HERE, KEYS, PINS, REPO, SEEDS, load
from margins import RULES, audit, feasible, force
from response import LEVEL, MAIN, SIDE, TRAIN, UNKNOWN, WIDE, columns
from response_check import check_lock
from same_amounts import bootstrap, pairs, win


class Refit(unittest.TestCase):
    def test_no_target_in_fit(self):
        counts = {
            "copd": (256, 108, 59, 251),
            "alz": (56, 7, 61, 20),
            "osteo": (173, 121, 18, 239),
        }
        for d in PINS:
            root = HERE / d / "response"
            check_lock(root)
            f = load(root / "features.csv")
            self.assertEqual(
                tuple(f.panel.eq(n).sum() for n in (TRAIN, MAIN, UNKNOWN, WIDE)),
                counts[d],
            )
            train = f[f.panel.eq(TRAIN)]
            rest = f[~f.panel.eq(TRAIN)]
            self.assertFalse(set(train.family) & set(rest.family))
            self.assertTrue(train.groupby("family").fold.nunique().eq(1).all())
            self.assertTrue(train.label.notna().all())
            self.assertTrue(rest.label.isna().all())
            self.assertTrue(rest.fold.eq(-1).all())
            names = list(load(root / "weights.csv").columns[1:])
            self.assertEqual(len(names), 16)
            self.assertFalse(set(names) & set(LEVEL))
            self.assertEqual(names[-2:], SIDE)
            trans = load(root / "transforms.csv").set_index("feature")
            np.testing.assert_allclose(
                train[names].mean().to_numpy(), trans.loc[names, "mean"]
            )
            ranked = load(root / "missing.csv")
            for m in RULES:
                self.assertEqual(
                    sorted(ranked["Rank " + m]), list(range(1, len(ranked) + 1))
                )
                self.assertTrue(
                    ranked.sort_values("Rank " + m)[m].is_monotonic_decreasing
                )

    def test_measured_response_each_amount(self):
        raw = pd.DataFrame(
            {
                "scope": "all",
                "key": "x",
                "low": 1,
                "high": 2,
                "plates": [2, 3, 4, 2],
                "line": ["a", "b", "a", "b"],
                "pert_dose": [1, 1, 2, 2],
                "first_direct": [0, 3, 6, 1],
                "later_direct": [4, 2, 5, 8],
            }
        )
        np.testing.assert_allclose(columns(raw)[SIDE], [[1, 3]])
        for damaged in (
            raw.iloc[1:],
            pd.concat([raw, raw.iloc[1:2]]),
            raw.assign(plates=1),
            raw.assign(first_direct=np.nan),
            raw.assign(pert_dose=3),
        ):
            with self.assertRaises(ValueError):
                columns(damaged)

    def test_shift(self):
        x = load(HERE / "alz/response/shifts.csv")
        z = x[x.panel.eq(UNKNOWN)]
        self.assertEqual(set(z.rule), set(RULES) - {"Median"})
        self.assertTrue(z.outside.eq(43).all() and z.all_in_range_first.all())
        self.assertEqual(z.old_outside.sum(), 0)
        self.assertEqual(
            z.set_index("rule").loc[SEEDS, "refit_outside"].tolist(), [6, 7]
        )

    def test_hands_off_families_and_ties(self):
        raw = pd.DataFrame(
            {
                "family": list("aabcde"),
                "low": [1, 1, 1, 1, 1, 2],
                "high": [3, 3, 3, 3, 4, 3],
                "minimum": [2, 7, 2, 6, 1, 4],
            }
        )
        a, b = pairs(raw)
        self.assertEqual(list(zip(a, b)), [(0, 3), (1, 2), (1, 3), (2, 3)])
        x = np.array([[0, 1], [1, 3], [1, 4], [2, 3], [0, 0], [0, 0]])
        hits = win(x, raw.minimum.to_numpy(), a, b)
        np.testing.assert_allclose(hits, [[1, 1], [0.5, 0], [0, 0.5], [1, 0]])
        # Recreate each family draw explicitly. Multiple copies of a family
        # multiply all its comparisons but never introduce within-family pairs.
        boot = bootstrap(raw, a, b, hits)
        draws = np.random.default_rng(20261217).integers(0, 5, (2000, 5))
        idx = np.array([0, 0, 1, 2, 3, 4])
        answer = []
        for draw in draws:
            weights = Counter(draw)
            copies = [
                v
                for i, j, v in zip(a, b, hits)
                for _ in range(weights[idx[i]] * weights[idx[j]])
            ]
            if copies:
                answer.append(np.mean(copies, axis=0))
        np.testing.assert_allclose(boot, answer)

    def test_all_head_to_heads(self):
        details = load(HERE / "comparisons_at_same_levels.csv")
        for d in PINS:
            observed = details[details.disease.eq(d)]
            self.assertTrue(observed.family_a.ne(observed.family_b).all())
            self.assertTrue(observed.score_a.ne(observed.score_b).all())
            y = load(HERE / d / "response/features.csv")
            z = y[y.panel.eq(MAIN)].sort_values("key")
            allowed = {
                (a.key, b.key)
                for a, b in combinations(z.itertuples(), 2)
                if a.family != b.family and a.low == b.low and a.high == b.high
            }
            self.assertTrue(set(zip(observed.a, observed.b)).issubset(allowed))
            self.assertFalse(observed.duplicated(["a", "b"]).any())
            for name in RULES:
                pred = load(HERE / d / "response/predictions.csv.gz")
                m = pred[pred.panel.eq(MAIN)].set_index("key")[name]
                diff = observed.a.map(m) - observed.b.map(m)
                expected = (
                    1 + np.sign(diff) * np.sign(observed.score_a - observed.score_b)
                ) / 2
                np.testing.assert_array_equal(observed[name], expected)

    def test_possible_gains_and_conditionals(self):
        for mask in (
            [],
            [[1, 1, 0, 0, 0]] * 2 + [[0, 0, 1, 1, 1]],
            [[1, 1, 1, 1, 1]] * 3,
            np.random.default_rng(15).integers(0, 2, size=(12, 5)),
        ):
            r = np.array(mask, dtype=int).reshape(-1, 5)
            truth = Counter()
            forced = np.zeros((len(r), 2), dtype=int)
            for bits in product([0, 1], repeat=len(r)):
                sums = np.asarray(bits, dtype=int) @ r
                diff = min(sums[:2]) - max(sums[2:])
                truth[int(diff)] += 1
                if diff >= 2:
                    for i, b in enumerate(bits):
                        forced[i, b] += 1
            self.assertEqual(feasible(r), truth)
            self.assertEqual(audit(r), truth)
            self.assertEqual(force(r), list(map(tuple, forced)))

    def test_shared_budget(self):
        side = load(HERE / "joint.csv").set_index(KEYS)
        root = REPO / "docs/comparisons"
        orig = set(map(tuple, load(root / "first-tests.csv")[KEYS].to_numpy()))
        new = set(side[side.response_first].index)
        self.assertEqual(orig, set(side[side.original_first].index))
        self.assertEqual(
            (len(orig), len(new), len(orig & new), len(orig | new)), (29, 40, 19, 50)
        )
        doc = (root / "index.html").read_text()
        js = json.loads(doc.split('id="records">')[1].split("</script>", 1)[0])
        for label, rows, tag in [
            ("shared-tests", orig & new, "both"),
            ("all-tests", orig | new, "combined"),
        ]:
            frame = load(root / (label + ".csv")).set_index(KEYS)
            self.assertEqual(set(frame.index), rows)
            self.assertTrue(frame.new.eq(4).all() and frame.direct_open.all())
            self.assertEqual(
                {(r["disease"], r["key"]) for r in js if tag in r["tags"]}, rows
            )
        for tag, n in (("shift", 27), ("stable", 5), ("flagged", 4), ("growthboth", 2)):
            self.assertEqual(sum(tag in row["tags"] for row in js), n)

    def test_locked_results(self):
        x = load(HERE / "margins.csv")
        z = x[x.state.eq("fixed")].set_index(["disease", "version"])
        self.assertEqual(len(z), 6)
        for d, old, new in (("copd", 0, 1), ("osteo", 0, 0), ("alz", 182, 4124937)):
            self.assertEqual(z.loc[(d, "original"), "gain_of_two"], old)
            self.assertEqual(z.loc[(d, "response"), "gain_of_two"], new)
            self.assertFalse(z.loc[(d, "response"), "warning_rule"])
        self.assertEqual(
            z.loc[("alz", "original"), "must_pass"], "carbamazepine | valproic acid"
        )
        self.assertIn("disulfiram", z.loc[("copd", "response"), "must_pass"])


if __name__ == "__main__":
    unittest.main()
