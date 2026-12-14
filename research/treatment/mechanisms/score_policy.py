"""Test the fixed controllers using exactly the already-adjudicated RNA family study."""

import argparse
import json

import numpy as np
import pandas as pd

from choose_policy import FIXED, HARD, area, freeze, label
from controllers import NORMAL, PRIMARY, RANDOM
from enrol import PROJECTS, place, save
from forecast import SLOTS
from preferences import folder
from propose import SEEDS


def metrics(choices, t):
    if (
        not t.index.is_unique
        or t.index.hasnans
        or not t.target_outcome.isin(["pass", "fail", "unknown"]).all()
    ):
        raise ValueError("Adjudication")
    if (
        not t.check_first.eq(t.supported & t.growth.eq("clear")).all()
        or not t.supported.eq(
            t.target_outcome.eq("pass") & t.lower_outcome.eq("pass")
        ).all()
    ):
        raise ValueError("Flags")
    rows = []
    for name, ids in choices.items():
        if len(ids) != SLOTS or len(set(ids)) != SLOTS or not set(ids) <= set(t.index):
            raise ValueError("Coverage")
        x = t.loc[ids]
        hits = x.target_outcome.eq("pass")
        miss = x.target_outcome.eq("unknown")
        c = choices[
            label(
                PRIMARY, SEEDS[1] if name.endswith(f"(seed {SEEDS[1]})") else SEEDS[0]
            )
        ]
        rows.append(
            {
                "method": name,
                "hits": hits.sum(),
                "families": x.family.nunique(),
                "hit_families": x.loc[hits, "family"].nunique(),
                "upper": hits.sum() + miss.sum(),
                "unresolved": miss.sum(),
                "at_lower": x.supported.sum(),
                "clear_both": x.check_first.sum(),
                "hit_warnings": (hits & x.growth.eq("warning")).sum(),
                "hit_growth_unknown": (
                    hits & ~x.growth.isin(["warning", "clear"])
                ).sum(),
                "average": x.target.mean(),
                "shared_with_primary": len(set(ids) & set(c)),
                "same_order": ids == c,
                "hit_keys": " ".join(x.index[hits]),
                "clear_keys": " ".join(x.index[x.check_first]),
            }
        )
    return pd.DataFrame(rows).set_index("method", verify_integrity=True)


def omit(t, picks):
    groups = []
    # Keep the budget fixed. Removing a family's evidence creates empty slots, never replacements.
    for seed in SEEDS:
        key = label(PRIMARY, seed)
        a = t.loc[picks[key]]
        for comp in (*[label(k, seed) for k in HARD], *FIXED):
            b = t.loc[picks[comp]]
            fc = sorted(set(a.family) | set(b.family))
            av = a.target_outcome.eq("pass")
            bv = ~b.target_outcome.eq("fail")
            for family in fc:
                left = av & (a.family != family)
                right = bv & (b.family != family)
                groups.append(
                    {
                        "seed": seed,
                        "comparator": comp,
                        "omitted": family,
                        "remaining_primary_hits": left.sum(),
                        "remaining_comparator_upper": right.sum(),
                        "margin": int(left.sum()) - int(right.sum()),
                    }
                )
    return pd.DataFrame(groups)


def gate(table, losses):
    a = table.loc[PRIMARY]
    baseline = table.loc[list(HARD) + list(FIXED)]
    seed = SEEDS[1]
    b = table.loc[label(PRIMARY, seed)]
    ref = table.loc[[label(RANDOM, seed), label(NORMAL, seed)]]
    margin = int(a.hits) - int(baseline.upper.max())
    defend = int(a.clear_both) - int(baseline.clear_both.max())
    repeat = int(b.hits) - int(ref.upper.max())
    drop = int(losses[losses.seed == SEEDS[0]].margin.min())
    return {
        "primary_verified": int(a.hits),
        "strongest_alternative_upper": int(baseline.upper.max()),
        "minimum_margin": margin,
        "minimum_clear_margin": defend,
        "repeat_margin": repeat,
        "after_one_family_removed": drop,
        "supports_independent_test": bool(margin >= 2 and defend >= 0 and repeat > 0),
    }


def evaluate(d, write):
    freeze(d, False)
    picks = json.loads((area(d) / "picks.json").read_text())
    truth = pd.read_csv(
        place(d) / "observed.csv",
        keep_default_na=False,
        na_values=[""],
        float_precision="round_trip",
    ).set_index("key", verify_integrity=True)
    official = pd.read_csv(
        area(d).parent / "2026-12-12-family-transfer/outcomes.csv",
        keep_default_na=False,
    )
    np.testing.assert_array_equal(truth.index, official.id)
    np.testing.assert_array_equal(truth.target_outcome, official.outcome)
    x = metrics(picks, truth)
    influence = omit(truth, picks)
    verdict = gate(x, influence)
    save(folder(d) / "test.csv", x.reset_index(), write)
    save(folder(d) / "influence.csv", influence, write)
    save(folder(d) / "decision.json", verdict, write)
    save(area(d) / "outcomes.csv", official, write)
    print(d, verdict, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for d in PROJECTS:
        evaluate(d, a.write)
