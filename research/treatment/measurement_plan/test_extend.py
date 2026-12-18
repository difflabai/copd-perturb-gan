"""Guard the new examples, exact amounts and independent comparison."""

import json
import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd

from common import PINS, load
from coverage_scores import PENDING
from extend_check import flags, gene_results
from extend_inputs import ALL, LOW, OUT, select
from extend_rank import OLD, lower_selection, training_support
from extend_retry import train_until_finished
from gemma_inputs import DEV, OUTCOME, SINGLE


def levels(*data):
    x = pd.DataFrame(data, columns=["comparison", "key", "family", "pert_dose", "fold"])
    return x.assign(name=x.key, n=1, side="low")


class ExtraTraining(unittest.TestCase):
    def setUp(self):
        self.prior = levels(
            (DEV, "a", "A", 1.0, 0),
            (SINGLE, "b", "B", 2.0, -1),
            (OUTCOME, "c", "C", 0.5, -1),
            (OUTCOME, "c", "C", 0.25, -1),
            (PENDING, "d", "D", 1.5, -1),
        )
        self.pool = levels(
            *[(DEV, "a", "A", v, 0) for v in (1.0, 0.25, 0.1, 2.0, 1.5, 3.0)]
        )

    def test_choose_by_metadata(self):
        added = select(self.pool, self.prior)
        self.assertEqual(added.pert_dose.tolist(), [0.1, 0.25, 2.0])
        self.assertEqual(added.requested.tolist(), [False, True, True])
        self.assertEqual(added.lower.tolist(), [True, True, False])

    def test_block_held_relatives_even_with_other_id(self):
        for bad in [
            self.pool.assign(family="C"),
            self.pool.assign(fold=-1),
            pd.concat([self.pool] * 2),
        ]:
            with self.assertRaisesRegex(ValueError, "overlap"):
                select(bad, self.prior)

    def test_lowest_per_parent_before_scoring(self):
        chosen = lower_selection(self.prior.iloc[::-1], 2.0)
        self.assertEqual(chosen.key.tolist(), ["c"])
        self.assertEqual(chosen.pert_dose.tolist(), [0.25])
        with self.assertRaisesRegex(ValueError, "Duplicated"):
            lower_selection(pd.concat([self.prior] * 2), 1)

    def test_nearby_is_not_exact_and_relatives_count_once(self):
        a = levels(
            (DEV, "a", "A", 0.5, 0),
            (DEV, "a2", "A", 0.5, 0),
            (DEV, "x", "X", 0.25, 1),
            (DEV, "e", "E", 3.0, 1),
            (SINGLE, "z", "Z", 0.50000001, -1),
        )
        t = training_support("copd", LOW, pd.concat([self.prior, a], ignore_index=True))
        self.assertTrue(t.within.all())
        self.assertEqual(t.same_families.tolist(), [0, 1, 1, 0, 0])

    def test_both_plates_must_pass_strictly(self):
        cut = SimpleNamespace(direct=0.2, separate=0.1)
        a = self.prior.iloc[:1]
        plate = {
            "first": 0.3,
            "later_direct": 0.2,
            "first_pg": 0.11,
            "later_separate": 0.1,
            "plates": 2,
        }
        v = gene_results(a, (cut, {("a", 1.0): plate}))
        self.assertFalse(v.pass_direct.any())
        self.assertFalse(v.pass_generated.any())
        with self.assertRaisesRegex(ValueError, "repeat"):
            gene_results(a, (cut, {("a", 1.0): {**plate, "plates": 1}}))

    def test_order_and_hit_requirements_are_separate(self):
        row = {
            "families": 30,
            "delta": 0.05,
            "lo": 0.001,
            "extra": 2,
            "new_families": 2,
            "extra_warnings": 0,
            "extra_missing": 0,
        }
        self.assertTrue(flags(row.copy())["ordering"])
        self.assertTrue(flags(row.copy())["gain"])
        for reason in [
            {"extra": 1},
            {"new_families": 1},
            {"extra_missing": 1},
            {"extra_warnings": 1},
        ]:
            z = flags({**row, **reason})
            self.assertFalse(z["gain"])
            self.assertTrue(z["ordering"])
        for reason in [{"families": 29}, {"lo": 0}]:
            z = flags({**row, **reason})
            self.assertFalse(z["gain"] or z["ordering"])
        self.assertFalse(flags({**row, "delta": 0.04999})["ordering"])

    def test_complete_runs_only(self):
        attempts = []

        def propose(rows, seed):
            self.assertEqual(seed, 251)
            yield 300, rows[0]
            if rows[0, 0] < 2:
                raise RuntimeError("Numerical failure at step 311")
            yield 750, rows[1]
            yield 1200, rows[2]

        data = np.arange(6).reshape(3, 2)
        v = dict(train_until_finished(propose, data, 251, attempts))
        self.assertEqual([r["order"] for r in attempts], ["draw", "shift 1"])
        self.assertEqual(attempts[0]["weights"], {"300": [0, 1]})
        self.assertEqual(np.vstack(list(v.values())).tolist(), [[2, 3], [4, 5], [0, 1]])
        self.assertTrue(np.array_equal(data, np.arange(6).reshape(3, 2)))

    def test_no_hiding_failure(self):
        def fail(data, seed):
            raise RuntimeError("Other error")

        def stop(data, seed):
            yield 300, data[0]

        data = np.eye(2)
        with self.assertRaisesRegex(RuntimeError, "Other error"):
            list(train_until_finished(fail, data, 251, []))
        with self.assertRaisesRegex(ValueError, "Missing checkpoints"):
            list(train_until_finished(stop, data, 251, []))

    def test_released_training_tables(self):
        count = 0
        exact = [0, 0, 0]
        for d in PINS:
            table = load(OUT / d / "training_support.csv")
            for i, stage in enumerate([OLD, LOW, ALL]):
                x = table[
                    table.training.eq(stage) & table.comparison.isin([OUTCOME, SINGLE])
                ]
                exact[i] += int(x.same_families.gt(0).sum())
                if i == 0:
                    count += len(x)
                    continue
                train = load(OUT / d / stage / "features.csv")
                dev = train[train.fold.ge(0)]
                self.assertTrue(
                    set(dev.family).isdisjoint(train[train.fold.lt(0)].family)
                )
                self.assertFalse(dev.duplicated(["key", "pert_dose"]).any())
                self.assertEqual(dev.groupby("family").fold.nunique().max(), 1)
                for seed in [22, 251]:
                    run = json.loads(
                        (OUT / d / stage / f"training_{seed}.json").read_text()
                    )
                    self.assertEqual(run["attempts"][-1]["result"], "completed")
                    self.assertEqual(run["release"], "0.18.1")
        self.assertEqual(count, 600)
        self.assertEqual(exact, [393, 466, 578])
