"""Regression tests, including independent counting against every small case."""

import itertools as it
import json
import unittest

import numpy as np
import pandas as pd

from audit import ORDERS, inspect_pair, priority, stop
from combine import concatenate
from common import HEAD, HERE, KEYS, LABELS, MISSING, MODELS, REPO, keymerge, load
from exposure import CARG, UME, VSM, amounts, free_peak, outcome
from order import alternative
from rank import ordering
from reuse import cheapest, choose, cost


class Planning(unittest.TestCase):
    def test_minimum_counts_exhaustive(self):
        for pattern in it.product([0, 1, 2, 3], repeat=5):
            counts = {2**i: n for i, n in enumerate(pattern) if n}
            earlier = choose(counts)
            if counts:
                self.assertEqual(earlier, tuple(sorted(counts, reverse=True)[:2]))
            independent = min(
                max(2 - counts.get(a, 0), 0) + max(2 - counts.get(b, 0), 0)
                for a, b in it.combinations([0.125, 0.25, 1, 2, 4, 8, 16], 2)
            )
            self.assertEqual(cost(cheapest(counts), counts), independent)
        self.assertEqual(choose({1: 2, 1.9: 3}), (1.9,))
        self.assertEqual(choose({1: 2, 2: 3}), (2, 1))
        self.assertEqual(cheapest({1: 2, 1.9: 1, 2.2: 1, 5: 1}), (5, 1))

    def test_reuse_assignments(self):
        rows = concatenate("reuse")
        levels = concatenate("reuse_levels")
        measured = rows[rows.observed_levels.gt(0)]
        self.assertEqual(len(measured), 137)
        self.assertEqual(
            measured.loc[~measured.already_missed, "name"].tolist(), ["bupropion"]
        )
        self.assertEqual(measured.model_first.sum(), 11)
        self.assertEqual(measured.growth_plan.sum(), 0)
        self.assertEqual(measured[measured.model_first].already_missed.sum(), 10)
        self.assertEqual(measured.already_missed.sum(), 136)
        self.assertEqual(measured.required_repeat_miss.sum(), 75)
        self.assertEqual(measured.all_levels_repeat_miss.sum(), 55)
        for f in ["any_retained_order", "any_two", "any_level_can_contribute"]:
            self.assertTrue((measured[f] == ~measured.already_missed).all())
        self.assertEqual(sum(measured.full_records[measured.already_missed]), 287)
        self.assertEqual(sum(measured.full_records[measured.required_repeat_miss]), 130)
        self.assertEqual(
            sum(measured.full_records[measured.all_levels_repeat_miss]), 110
        )
        self.assertEqual(len(levels), 265)
        self.assertEqual(levels.plates.sum(), 422)
        self.assertEqual(levels.plates.gt(1).sum(), 83)
        self.assertEqual(
            (rows.first_round.sum(), rows.maximum.sum(), rows.flexible_records.sum()),
            (416, 1663, 1947),
        )
        self.assertEqual(
            set(rows.name[rows.flexible_records.lt(rows.full_records)]),
            {"carbamazepine", "ketoprofen", "chlorthalidone"},
        )
        self.assertEqual(
            set(levels.name[levels.direct_hits.gt(0)]),
            {"vandetanib", "penicillin g", "bupropion"},
        )
        self.assertTrue(
            levels.direct_hits.le(1).all() and levels.particle_hits.le(1).all()
        )
        self.assertTrue(
            levels.direct_rest.dropna()
            .le(levels.direct_cut[levels.direct_rest.notna()])
            .all()
        )
        self.assertFalse(levels[levels.plates.eq(1)].repeat_miss.any())

    def test_reuse_no_implicit_cross_level_match(self):
        x = concatenate("reuse_levels")
        y = load(REPO / "docs/comparisons/first-tests.csv")
        q = x.merge(y, on=KEYS, validate="m:1")
        for name in ["first_level_uM", "other_level_uM"]:
            self.assertFalse(q[name].eq(q.level_uM).any())
        splits = concatenate("reuse_splits")
        self.assertEqual(len(splits), 240)
        self.assertFalse(splits.rest_direct.isna().any())
        # Every first-plate choice must disagree with at least one required part.
        for d in LABELS:
            a = load(HERE / d / "reuse_splits.csv")
            b = load(HERE / d / "reuse_levels.csv")
            b = b[b.plates.gt(1)].rename(columns={"level_uM": "pert_dose"})
            m = a.merge(b, on=["key", "pert_dose"], validate="m:1")
            self.assertEqual(len(m), len(a))
            for x, cut in [("direct", "direct_cut"), ("separate", "particle_cut")]:
                self.assertFalse((m[x].gt(m[cut]) & m["rest_" + x].gt(m[cut])).any())

    def test_free_peaks_and_pair_limits(self):
        self.assertAlmostEqual(
            free_peak(759, "pg/mL", 428.596, 0.11), 0.00019479883153365873
        )
        self.assertAlmostEqual(free_peak(2708, "ng/mL", 190.16, 1), 14.2406394615061)
        self.assertEqual(amounts([1, 3, 4, 8], 8), (4, 8))
        self.assertEqual(amounts([1, 3, 4, 8], np.nextafter(8, 0)), (1, 4))
        self.assertEqual(amounts([3, 4], 5), (None, 4))
        self.assertEqual(amounts([3, 4], 2), (None, None))
        for value in [0, -1, 1.01, np.nan]:
            with self.assertRaises(ValueError):
                free_peak(75, "pg/mL", 103, value)

    def test_no_imputation_from_a_miss_or_a_single_plate(self):
        cut = pd.Series({"direct": 1.0, "separate": 2.0})
        x = {
            "first": 1.1,
            "later_direct": np.nan,
            "first_pg": 2.0,
            "later_separate": 3.0,
        }
        y = {"first": 2.0, "later_direct": 2.0, "first_pg": 3.0, "later_separate": 3.0}
        self.assertEqual(outcome([], cut, "direct"), "no pair")
        self.assertEqual(outcome([x, y], cut, "direct"), "incomplete")
        self.assertEqual(outcome([x, y], cut, "particle"), "miss")
        self.assertEqual(outcome([y, y], cut, "direct"), "pass")

    def test_exposure_update(self):
        checks = load(HERE / "peak_checks.csv")
        main = checks[checks.analysis.eq("main")]
        sources = checks.drop_duplicates("code")
        self.assertEqual(len(sources), 28)
        self.assertEqual(len(main), 32)
        self.assertFalse(main[main.key.eq(UME)].pair.any())
        self.assertTrue(
            main.loc[main.pair, ["direct", "particle"]].eq("miss").all().all()
        )
        self.assertTrue(
            main.loc[main.key.eq(VSM), "peak_basis"].eq("measured free").all()
        )
        self.assertEqual(len(main[main.key.eq(VSM) & main.pair]), 16)
        self.assertFalse(main[main.key.eq(CARG)].free_uM.lt(10).any())
        self.assertEqual(set(checks.loc[checks.code.eq("CA7"), "high_uM"]), {3.33333})
        self.assertEqual(set(checks.loc[checks.code.eq("CA7"), "low_uM"]), {1.11111})
        missing = set()
        for r in main[main.pair].itertuples():
            for prefix in ["low", "high"]:
                if getattr(r, prefix + "_plates") == 1:
                    missing.add((r.disease, r.key, getattr(r, prefix + "_uM")))
        self.assertEqual(
            missing,
            {
                ("copd", CARG, 10.0),
                ("copd", CARG, 3.33333),
                ("osteo", CARG, 10.0),
                ("osteo", VSM, 0.02849),
            },
        )
        out = REPO / "docs/comparisons"
        for name in ["updates", "peak_checks", "lab_levels"]:
            self.assertEqual(
                (HERE / (name + ".csv")).read_bytes(),
                (out / (name.replace("_", "-") + ".csv")).read_bytes(),
            )
        g = load(HERE / "gaps.csv")
        after = load(out / "comparisons.csv")
        pd.testing.assert_frame_equal(after[g.columns], g)
        self.assertEqual(after.follow_up.notna().sum(), 5)
        self.assertTrue(after[after.follow_up.notna()].pg_difference.isna().all())

    def test_stop_both_directions(self):
        for states in it.product((False, True), repeat=8):
            a, b = states[:4], states[4:]
            for seq in ORDERS.values():
                for mode, passes in [
                    ("direct", all(a)),
                    ("generated", all(b)),
                    ("either", all(a) or all(b)),
                ]:
                    steps, n, result = stop(a, b, [1, 1, 3, 4], seq, mode)
                    self.assertEqual(result, passes)
                    self.assertEqual(sum([1, 1, 3, 4][j] for j in seq[:steps]), n)
                    if result:
                        self.assertEqual(n, 9)

    def test_single_miss_requires_retaining_previous_measurement(self):
        cut = pd.Series({"direct": 0.1, "separate": 0.2})
        sample = {
            "n": 1,
            "first": 0.1,
            "first_pg": 0.3,
            "later_direct": np.nan,
            "later_separate": np.nan,
            "all_miss": False,
        }
        row = inspect_pair(0.1, 0.2, {0.1: sample}, cut)
        self.assertFalse(row["direct_open"])
        self.assertTrue(row["generated_open"])
        self.assertEqual(
            (row["new"], row["missing_levels"], row["direct_max"], row["either_max"]),
            (3, 1, 0, 3),
        )
        self.assertEqual(inspect_pair(0.1, 0.2, {}, cut)["new"], 4)
        original = {
            **sample,
            "n": 2,
            "first": 0.3,
            "first_pg": 0.3,
            "later_direct": 0.15,
            "later_separate": 0.14,
        }
        row = inspect_pair(0.1, 0.2, {0.1: original, 0.2: sample}, cut)
        self.assertFalse(row["either_open"])
        self.assertEqual(row["new"], 1)
        self.assertFalse(row["all_miss"])

    def test_cost_based_choice_is_blind(self):
        x = pd.DataFrame(
            {
                "low": [0.02, 0.01, 0.04, 0.09],
                "high": [0.18, 0.20, 0.20, 0.27],
                "new": [2, 2, 2, 3],
                "direct_open": [1, 1, 0, 1],
            }
        )
        self.assertEqual(priority(x), 2)
        self.assertEqual(priority(x.drop(columns="direct_open")), 2)
        self.assertEqual(priority(x.assign(direct_open=True)), 2)

    def test_enumeration_without_replacement(self):
        for a, b in it.product(
            it.product([True, False], repeat=3), it.product([True, False], repeat=4)
        ):
            v = alternative(a, b)
            rows = [
                (i and k and j and l, not i and j and l, not (i and k) and j and l)
                for (i, j), (k, l) in it.product(
                    it.permutations(a, 2), it.permutations(b, 2)
                )
            ]
            np.testing.assert_allclose(
                [
                    v["two_each"],
                    v["miss_low_second_pair"],
                    v["miss_either_second_pair"],
                ],
                np.mean(rows, axis=0),
                atol=1e-14,
                rtol=0,
            )

    def test_fail_closed_on_join(self):
        a = pd.DataFrame({"key": [1, 2]})
        with self.assertRaises(ValueError):
            keymerge(a, a.iloc[:1], "key")
        with self.assertRaises(ValueError):
            keymerge(a, pd.concat([a, a]), "key")

    def test_tie_id(self):
        a = pd.DataFrame(
            {"key": ["b", "a", "c"], **{rule: [0.2, 0.2, 0.3] for rule in MODELS}}
        )
        t = ordering(a)
        for rule in MODELS:
            self.assertEqual(t[HEAD + rule].tolist(), [3, 2, 1])

    def test_recompute_selection_margins(self):
        v = concatenate("predictions").merge(
            load(HERE / "choices.csv")[KEYS + ["direct_open", "new", "pg_difference"]],
            on=KEYS,
            validate="1:1",
        )
        wanted = set()
        for r in load(HERE / "differences.csv").itertuples():
            s = v[v.disease.eq(r.disease)].set_index("key")
            one = set(s.index[s[HEAD + r.model] <= 10])
            two = set(s.index[s[HEAD + r.against] <= 10])
            self.assertEqual((len(one), len(two)), (10, 10))
            ids = sorted(one ^ two)
            wanted.update((r.disease, k) for k in ids)
            self.assertEqual(len(ids), r.different)
            self.assertEqual(s.loc[ids, "new"].sum(), r.new)
            x = [1 if k in one else -1 for k in ids if s.loc[k, "direct_open"]]
            scores = [
                sum(k * m for k, m in zip(x, values, strict=True))
                for values in it.product([0, 1], repeat=len(x))
            ]
            self.assertEqual(
                (min(scores), max(scores)), (r.with_misses_low, r.with_misses_high)
            )
        self.assertEqual(wanted, set(map(tuple, v[v.pg_difference][KEYS].values)))

    def test_all_costs_and_opportunities(self):
        old = load(HERE / "decisions.csv")
        primary = load(HERE / "gaps.csv")
        u = primary[primary.pg_difference.eq(True)]
        replay = concatenate("replay")
        history = concatenate("order")
        m = concatenate("options")
        self.assertEqual(
            (len(old), old.key.nunique(), len(old[old.high.notna()])), (1051, 593, 236)
        )
        self.assertTrue(old[old.lab.eq(MISSING)].high.isna().all())
        self.assertEqual(len(primary), 710)
        self.assertTrue(primary.lab.eq(MISSING).all())
        self.assertEqual(primary.minimum.sum(), 1950)
        self.assertEqual(len(m), 1527)
        self.assertTrue(
            (m.low * 2 <= m.high).all()
            and (m.high <= m.free_peak).all()
            and m.high.le(1.25).all()
        )
        self.assertTrue((m.references >= 3).all())
        self.assertFalse((m.under_peak & m.warning).any())
        self.assertEqual(
            (m.primary.sum(), m.same_plan.sum(), m.exact_growth.sum()), (138, 1, 3)
        )
        self.assertEqual((m[m.primary].new.sum(), m[m.cheapest].new.sum()), (489, 468))
        self.assertEqual(m[m.cheapest & ~m.primary].direct_open.sum(), 0)
        self.assertEqual((len(u), u.new.sum(), u.direct_max.sum()), (42, 140, 116))
        self.assertEqual(
            (u.direct_open.eq(True).sum(), u.all_miss.eq(True).sum()), (29, 6)
        )
        self.assertEqual(
            u[u.direct_open.eq(True)].groupby("disease").size().to_dict(),
            {"copd": 7, "osteo": 7, "alz": 15},
        )
        self.assertTrue(u.loc[u.direct_open.eq(True), "new"].eq(4).all())
        s = replay.merge(history, on=[*KEYS, "panel", "low", "high"], validate="1:1")
        self.assertEqual(len(s), 746)
        self.assertTrue(s.lower_direct.eq(s.fixed).all())
        self.assertTrue(s.fixed_pass.eq(s.hit).all())
        self.assertTrue(s.fixed_pass.eq(s.two_each_y).all())
        self.assertTrue(
            s.loc[s.shared.gt(0), "fixed_pass"]
            .eq(s.loc[s.shared.gt(0), "shared_hit"])
            .all()
        )
        self.assertEqual(
            s.groupby("panel").ways.sum().to_dict(),
            {"in range": 2429, "without cap": 6094},
        )
        self.assertEqual(s[s.panel.eq("in range")].missed_then_positive.sum(), 3)
        self.assertEqual(s[s.miss_either_second_pair.gt(0)].name_x.nunique(), 4)

    def test_no_unreported_outcome_imputed(self):
        g = load(HERE / "gaps.csv")
        print_counts = g[g.separate.notna()].groupby("disease").size()
        self.assertEqual(print_counts.to_dict(), {"copd": 156, "osteo": 34, "alz": 132})
        self.assertEqual(g.result_known.eq(False).sum(), 33)
        self.assertTrue(g[g.result_known.ne(True)].observed_signal.isna().all())
        self.assertEqual(g.observed_signal.eq(True).sum(), 7)
        self.assertEqual(g.within_estimate.eq(True).sum(), 22)
        self.assertFalse(
            (g.observed_signal.eq(True) & g.within_estimate.eq(True)).any()
        )
        self.assertTrue(g[g.separate.isna()].test_level.isna().all())
        self.assertTrue(g[g.free_peak.isna()].within_estimate.isna().all())
        coverage = load(HERE / "reviews.csv")
        self.assertEqual(
            (
                len(coverage),
                coverage.n.sum(),
                coverage.possible_count.gt(0).sum(),
                coverage.possible_count.gt(1).sum(),
            ),
            (96, 158, 44, 26),
        )

    def test_database(self):
        h = (REPO / "docs/comparisons/index.html").read_text()
        rows = json.loads(h.split('id="records">')[1].split("</script>", 1)[0])
        self.assertEqual(len(rows), 710)
        self.assertEqual(len({(r["disease"], r["key"]) for r in rows}), 710)
        self.assertTrue(
            all(
                r["disease"] in LABELS
                and "link" not in r
                and r["key"].startswith("CHEMBL")
                and r["status"]
                for r in rows
            )
        )
        self.assertTrue(all("nan" not in str(r["notes"]).lower() for r in rows))
        self.assertEqual(len([r for r in rows if "first" in r["tags"]]), 29)
        self.assertEqual(len([r for r in rows if "four" in r["tags"]]), 4)
        self.assertEqual(sum("signals" in v["tags"] for v in rows), 7)
        self.assertEqual(sum("updated" in v["tags"] for v in rows), 5)
        self.assertEqual(sum("skip" in v["tags"] for v in rows), 136)
        self.assertEqual(sum("strict" in v["tags"] for v in rows), 75)


if __name__ == "__main__":
    unittest.main()
