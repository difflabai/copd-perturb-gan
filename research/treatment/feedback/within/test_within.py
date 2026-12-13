"""Isolation, five-slot accounting and reproducibility checks."""

import json
import unittest
from dataclasses import replace
from unittest.mock import patch

import numpy as np
import pandas as pd

# isort: off
from within_data import (
    TASKS,
    LEARN,
    CHOOSE,
    HALF,
    TEST,
    SEEDS,
    batch,
    check_stages,
    folder,
    examples,
    payoff,
    score,
)
from within_choose import choose, FIXED, SAMPLED, CROSS, SLOTS, sensitivity, tag, EARLY
from within_results import all_proposals, decisions, locked
from fitness import Batch


def sample(prefix="q"):
    keys = np.array([prefix + str(i) for i in range(6)])
    x = np.zeros((6, 15))
    x[:, 14] = np.arange(6) / 6
    return Batch("copd", keys, keys, x, np.eye(6), np.array([1, 1, 0, 0, 0, -1]))


class Within(unittest.TestCase):
    def test_order_rewards_earlier_hits_after_net_and_hits(self):
        self.assertEqual(payoff([1, 1, 0, 0, -1]), (1, 2, 8))
        self.assertGreater(payoff([1, -1, 0, 0, 1]), payoff([1, 0, 0, 0, 0]))
        self.assertGreater(payoff([1, 0, 0, 0, 0]), payoff([0, 0, 1, 0, 0]))
        for bad in [[], [0] * 6, [1, 1, 1, 1, 2]]:
            with self.assertRaises(ValueError):
                payoff(bad)

    def test_zero_weight_ties_and_ordered_support(self):
        p = sample()
        weights = np.vstack([np.eye(16)[14], np.zeros((2, 16))])
        _, ix, orders = score(p, weights)
        self.assertEqual(ix, [1, 2, 0])
        self.assertEqual(orders[1].tolist(), [0, 1, 2, 3, 4])
        target = replace(sample("r"), y=None)
        winner, choices, *_ = choose(p, target, weights)
        self.assertEqual(winner, 1)
        self.assertEqual(choices[winner].tolist(), target.ids[:5].tolist())

    def test_no_test_reward(self):
        v = sample()
        t = replace(sample("z"), y=None)
        w = np.eye(16)
        for selection, target in [
            (t, v),
            (v, v),
            (v, replace(v, y=None)),
            (v, replace(t, study="osteo")),
        ]:
            with self.assertRaises(ValueError):
                choose(selection, target, w)
        with self.assertRaises(ValueError):
            score(t, w)

    def test_dynamic_similarity_after_first_pick(self):
        p = sample()
        fp = p.fp.copy()
        fp[5, 4] = fp[4, 5] = 0.9
        w = np.eye(16)[14] - np.eye(16)[15]
        self.assertEqual(replace(p, fp=fp).order(w)[:2].tolist(), [5, 3])

    def test_real_partitions_are_disjoint(self):
        for d, n in zip(TASKS, (64, 38, 123), strict=True):
            q, r = check_stages(d)
            self.assertEqual(len(q) - len(r), n)
            self.assertTrue(q.groupby("group").split.nunique().eq(1).all())
            p = batch(d, TEST)
            self.assertIsNone(p.y)
            self.assertTrue(set(p.ids).isdisjoint(r.index))
            self.assertTrue(set(batch(d, HALF).ids) < set(batch(d, LEARN).ids))
            self.assertTrue(set(batch(d, CHOOSE).ids).isdisjoint(batch(d, LEARN).ids))

    def test_saved_examples_depend_only_on_initial_families(self):
        for d in TASKS:
            p = batch(d, LEARN)
            for seed in SEEDS:
                e, _rng, start, ix, _, _ = examples(p, seed)
                a = json.loads((folder(d) / f"examples-{seed}.json").read_text())
                np.testing.assert_array_equal(a, e)
                np.testing.assert_array_equal(e, start[ix])
                self.assertEqual(len(set(ix)), 20)
                self.assertEqual(start.shape, (64, 16))

    def test_mask_preserves_other_coordinates(self):
        t = batch("copd", TEST)
        reduced = sensitivity(t, "no_state")
        np.testing.assert_array_equal(reduced.x[:, [8, 10]], 0)
        np.testing.assert_array_equal(t.x[:, 14], reduced.x[:, 14])
        np.testing.assert_allclose(
            reduced.x[:, 13], np.delete(t.x[:, :11], [8, 10], axis=1).std(1)
        )
        early = sensitivity(t, "no_early")
        np.testing.assert_array_equal(early.x[:, 14], 0)
        np.testing.assert_array_equal(early.x[:, :14], t.x[:, :14])

    def test_stale_decisions_rejected(self):
        with (
            patch("within_results.information", return_value={"picks": "changed"}),
            patch("pathlib.Path.read_text", return_value='{"picks":"original"}'),
            self.assertRaisesRegex(ValueError, "changed"),
        ):
            locked("copd")

    def test_proposal_identity_and_missing_outcome(self):
        t = pd.DataFrame(
            {
                "outcome": ["unknown", "pass", "fail", "fail", "fail"],
                "warning": [False, False, True, False, False],
                "reward": [0, 1, -1, 0, 0],
            },
            index=list("abcde"),
        )
        picks = {"m": list("abcde")}
        frame = pd.DataFrame(
            [
                dict(
                    method="m",
                    index=0,
                    chosen=True,
                    **dict(zip(SLOTS, picks["m"], strict=True)),
                )
            ]
        )
        _, dist = all_proposals(t, frame, picks)
        self.assertEqual(dist.unknown_selected.item(), 1)
        self.assertEqual(dist.net_selected.item(), 0)
        with self.assertRaisesRegex(ValueError, "differs"):
            all_proposals(t, frame, {"m": list("bacde")})

    def test_decision_demands_both_populations_and_checks_unknowns(self):
        names = [*FIXED, *[tag(m, s) for s in SEEDS for m in SAMPLED]]
        k = next(iter(CROSS))
        t = pd.DataFrame(
            {"outcome": ["pass"] * 4 + ["fail"] * 6, "group": list("abcdefghij")},
            index=list("abcdefghij"),
        )
        picks = {m: list("fghij") for m in names}

        def calc():
            table = pd.DataFrame(
                [
                    {
                        "method": m,
                        "hits": 4 if m.startswith(k) else 0,
                        "upper": 4 if m.startswith(k) else 0,
                        "warning": 0,
                        "families": 4,
                    }
                    for m in picks
                ]
            )
            return table, decisions(t, picks, table)["methods"][k]

        picks[k] = list("abcde")
        self.assertFalse(calc()[1]["replicate"])
        picks[tag(k, SEEDS[1])] = list("abcde")
        frame, res = calc()
        self.assertTrue(res["replicate"])
        self.assertFalse(res["matching_helped"])
        frame.loc[frame.method.eq(EARLY), "upper"] = 4
        self.assertFalse(decisions(t, picks, frame)["methods"][k]["replicate"])

    def test_equal_budgets_fill_from_ridge_without_replacing_first_five(self):
        from more_slots import union

        base = list("abcdefghij")
        self.assertEqual(union(base, list("adklm")), list("abcdeklmfg"))
        self.assertEqual(union(base, list("abcde")), base)
        self.assertEqual(union(base, list("klmno")), list("abcdeklmno"))
        with self.assertRaises(ValueError):
            union(base, list("jjxyz"))

    def test_incremental_family_count_and_unknown(self):
        from more_results import evaluate
        from within_choose import RIDGE

        labels = list("abcdefghijk")
        t = pd.DataFrame(
            {
                "outcome": ["pass"]
                + ["fail"] * 6
                + ["pass", "fail", "unknown", "pass"],
                "warning": False,
                "group": list("abcdefghija"),
            },
            index=labels,
        )
        base = labels[:10]
        x = evaluate(t, {RIDGE: base, EARLY: base, "pair": list("abcdekhijf")})
        result = x[(x.method == "pair") & x.n.eq(10)].iloc[0]
        self.assertEqual(
            (result.hits, result.upper, result.new_hit_families), (3, 4, 1)
        )
        self.assertEqual(result.min_delta_ridge, 0)
        with self.assertRaises(ValueError):
            evaluate(t, {RIDGE: base, EARLY: base, "pair": base[::-1]})

    def test_without_neural_forecasts_drops_combined_inputs_and_recomputes_spread(self):
        from input_checks import restrict

        p = sample()
        w = np.arange(16, dtype=float)
        x = np.arange(90, dtype=float).reshape(6, 15)
        q = replace(p, y=None, x=x)
        v, weights = restrict(q, w, "no_neural_forecasts")
        np.testing.assert_array_equal(v.x[:, :3], x[:, :3])
        np.testing.assert_array_equal(v.x[:, 3:11], 0)
        np.testing.assert_allclose(v.x[:, 13], x[:, :3].std(1))
        np.testing.assert_array_equal(v.x[:, [11, 12, 14]], x[:, [11, 12, 14]])
        np.testing.assert_array_equal(weights, w)
        np.testing.assert_array_equal(q.x, np.arange(90).reshape(6, 15))
        with self.assertRaises(ValueError):
            restrict(p, w, "no_cellgemma")

    def test_reduced_refit_blocks_label_and_feature_leakage(self):
        from refit_lists import rank

        train = sample()
        q = replace(sample("t"), y=None)
        with self.assertRaises(ValueError):
            rank(train, train, "full")
        with self.assertRaises(ValueError):
            rank(train, replace(train, y=None), "full")
        a, w = rank(train, q, "no_neural_forecasts")
        x = train.x.copy()
        x[:, 3:11] = np.arange(48).reshape(6, 8)
        b, v = rank(replace(train, x=x), replace(q, x=x), "no_neural_forecasts")
        self.assertEqual(a, b)
        np.testing.assert_array_equal(w, v)
        np.testing.assert_array_equal(v[3:11], 0.0)

    def test_uncertain_slots_and_concentration_in_a_family_block_gain(self):
        from refit_results import evaluate, REDUCTIONS, SIZES

        t = pd.DataFrame(
            {
                "outcome": ["fail"] * 9 + ["unknown", "pass", "pass"],
                "warning": False,
                "group": list("abcdefghijkl"),
            },
            index=list("abcdefghijkl"),
        )
        lists = {
            name + " / " + label: list("abcdefghij")
            for name in SIZES
            for label in REDUCTIONS.values()
        }
        lists[EARLY] = list("abcdefghij")
        full = "Ridge / all forecasts"
        lists[full] = list("abcdefghkl")

        def flag():
            a = evaluate(t, lists)
            return bool(a.loc[(a.method == full) & a.n.eq(10), "passes"].item())

        self.assertTrue(flag())
        t.loc["l", "group"] = "k"
        self.assertFalse(flag())
        t.loc["l", "group"] = "l"
        t.loc["i", "outcome"] = "unknown"
        self.assertFalse(flag())
