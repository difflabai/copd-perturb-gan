"""Check the frozen response lists on known pairs with family-level uncertainty."""

import argparse
import json

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from common import HERE, PINS, SEEDS, fingerprint, load, publish, same, source
from response import BASE, MAIN, REF, ROUND, UNKNOWN, WIDE

FIT = BASE[1:]
COMPARE = [
    *BASE,
    "Mean",
    "Weaker median",
    *["Old " + m for m in FIT],
    *["Centered " + m for m in FIT],
]
IDENT = ["panel", "key", "family", "low", "high"]


def check_lock(folder):
    hashes = json.loads((folder / "lock.json").read_text())
    if len(hashes) != 13 or not all(
        fingerprint(folder / k) == v for k, v in hashes.items()
    ):
        raise ValueError("Changed inputs or predictions")


def summary(d, frame, candidates, scores):
    from fit import correlations

    info = []
    chosen = {}
    for rule in scores:
        winners = candidates.sort_values([rule, "key"], ascending=[False, True]).head(
            10
        )
        chosen[rule] = winners.key.to_list()
        q = frame.set_index("key").loc[winners.key]
        info.append(
            {
                "disease": d,
                "panel": frame.panel.iloc[0],
                "rule": rule,
                "drugs": len(frame),
                "families": frame.family.nunique(),
                "places": len(q),
                "repeats": int(q.pass_direct.sum()),
                "total_repeats": int(frame.pass_direct.sum()),
                "repeat_families": q.loc[q.pass_direct, "family"].nunique(),
                "positive": int(q.positive_target.sum()),
                "both_patterns": int(q.joint.sum()),
                "both_and_growth": int(q.both.sum()),
                "growth_warnings": int(q.growth.eq("warning").sum()),
                "growth_unknown": int(q.growth.eq("unknown").sum()),
                "enrichment_tail": hypergeom.sf(
                    q.pass_direct.sum() - 1, len(frame), frame.pass_direct.sum(), len(q)
                ),
                "rho": float(
                    correlations(candidates[rule].to_numpy(), frame.minimum.to_numpy())
                ),
            }
        )
    return pd.DataFrame(info), chosen


def paired(d, candidates, frame):
    from evaluate import family_draws
    from fit import correlations

    x = candidates[COMPARE].to_numpy()
    y = frame.minimum.to_numpy()
    rho = correlations(x, y)
    draws = []
    for i in family_draws(frame.family.to_numpy()):
        if np.ptp(y[i]) == 0:
            continue
        v = x[i]
        draws.append(np.where(np.ptp(v, axis=0) > 0, correlations(v, y[i]), np.nan))
    bootstrap = np.array(draws)
    out = []
    for j, rule in enumerate(COMPARE):
        against = ["absolute"]
        if rule in FIT:
            against.extend(["Old " + rule, "Centered " + rule])
        if rule in SEEDS:
            against.extend([*REF, "Mean", "Weaker median"])
        for ref in against:
            actual = rho[j]
            r = bootstrap[:, j]
            if ref != "absolute":
                k = COMPARE.index(ref)
                actual -= rho[k]
                r = r - bootstrap[:, k]
            r = r[np.isfinite(r)]
            lo, hi = np.quantile(r, [0.025, 0.975]) if len(r) else (np.nan, np.nan)
            out.append(
                {
                    "disease": d,
                    "panel": frame.panel.iloc[0],
                    "rule": rule,
                    "against": ref,
                    "estimate": actual,
                    "low": lo,
                    "high": hi,
                    "draws": len(r),
                }
            )
    return pd.DataFrame(out)


def shift(d, t):
    q = t[t.panel.ne("development")].copy()
    out = []
    for panel, part in q.groupby("panel"):
        for r in FIT:
            old = part["Old " + r]
            delta = old - part["Centered " + r]

            def idx(k, part=part):
                return part.sort_values([k, "key"], ascending=[False, True]).index[:10]

            a = idx("Old " + r)
            b = idx("Centered " + r)
            c = idx(r)
            leverage = delta.abs() > part["Centered " + r].abs()
            out.append(
                {
                    "disease": d,
                    "panel": panel,
                    "rule": r,
                    "rows": len(part),
                    "exact_pair": part.exact_training_pair.sum(),
                    "outside": part.outside_training_range.sum(),
                    "largest_distance": part.max_abs_standardized_log.max(),
                    "max_score_shift": delta.abs().max(),
                    "median_abs_shift": delta.abs().median(),
                    "amount_component_larger": int(leverage.sum()),
                    "places": len(a),
                    "kept_centered": len(a.intersection(b)),
                    "kept_refit": len(a.intersection(c)),
                    "old_outside": part.loc[a, "outside_training_range"].sum(),
                    "centered_outside": part.loc[b, "outside_training_range"].sum(),
                    "refit_outside": part.loc[c, "outside_training_range"].sum(),
                    "all_in_range_first": bool(
                        part.outside_training_range.any()
                        and (~part.outside_training_range).any()
                        and old[part.outside_training_range].max()
                        < old[~part.outside_training_range].min()
                    ),
                }
            )
    return pd.DataFrame(out)


def run(d, check):
    root, _ = source(d)
    out = HERE / d / "response"
    check_lock(out)
    predictions = load(out / "predictions.csv.gz")
    scores = list(predictions.columns[9:])
    if (
        len(scores) != 39
        or not set(COMPARE).issubset(scores)
        or not np.isfinite(predictions[scores]).all().all()
    ):
        raise ValueError("Missing rules")
    targets = load(root / "paired_levels/outcomes.csv")
    metadata = load(root / "paired_levels/results.csv")
    observed = predictions[~predictions.panel.eq(UNKNOWN)]
    if len(observed.merge(targets, on=IDENT, validate="1:1")) != len(targets) or len(
        observed
    ) != len(targets):
        raise ValueError("Frozen panel")
    lists = load(out / "lists.csv")
    results = []
    intervals = []
    for panel in [MAIN, WIDE]:
        x = predictions[predictions.panel.eq(panel)].sort_values(
            "key", ignore_index=True
        )
        y = targets[targets.panel.eq(panel)].sort_values("key", ignore_index=True)
        if not x[IDENT].equals(y[IDENT]):
            raise ValueError("Outcomes do not match lists")
        main, chosen = summary(d, y, x, scores)
        saved = {
            k: part.sort_values("rank").key.tolist()
            for k, part in lists[lists.panel.eq(panel)].groupby("model")
        }
        if saved != chosen:
            raise ValueError("Different top ten")
        if panel == MAIN and len(x) >= 10:
            folder = root.parent / "rounds" / ROUND
            if chosen != json.loads((folder / "picks.json").read_text()):
                raise ValueError("Registration")
            publish(
                folder / "outcomes.csv",
                pd.DataFrame(
                    {"id": y.key, "outcome": np.where(y.pass_direct, "pass", "fail")}
                ),
                check,
            )
        old = metadata[metadata.panel.eq(panel) & metadata.subset.eq("all")].set_index(
            "rule"
        )
        current = main.set_index("rule")
        for rule in BASE:
            for one, two in [
                ("rho", "rho"),
                ("repeats", "repeat10"),
                ("growth_warnings", "warning10"),
            ]:
                same(current.at["Old " + rule, one], old.at[rule, two])
        results.append(main)
        intervals.append(paired(d, x, y))
    results = pd.concat(results, ignore_index=True)
    intervals = pd.concat(intervals, ignore_index=True)
    shifts = shift(d, predictions)
    a = results[results.panel.eq(MAIN)].set_index("rule")
    q = intervals[
        intervals.panel.eq(MAIN)
        & intervals.rule.isin(SEEDS)
        & intervals.against.isin(REF)
    ]
    decisions = {
        "enough_families": int(a.families.min()) >= 30,
        "full_lists": bool(a.places.eq(10).all()),
        "both_corr": bool(len(q) == 6 and q.low.gt(0).all()),
        "two_extra": bool(
            a.loc[SEEDS, "repeats"].min() >= 2 + a.loc[REF, "repeats"].max()
        ),
        "two_families": bool(a.loc[SEEDS, "repeat_families"].min() >= 2),
        "warnings": bool(
            a.loc[SEEDS, "growth_warnings"].max() <= a.loc[REF, "growth_warnings"].min()
        ),
    }
    publish(out / "evaluation.csv", results, check)
    publish(out / "intervals.csv", intervals, check)
    publish(out / "shifts.csv", shifts, check)
    publish(
        out / "decision.json",
        {
            "checks": decisions,
            "advance": all(decisions.values()),
            "outcomes": fingerprint(root / "paired_levels/outcomes.csv"),
        },
        check,
    )
    print(d, decisions)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.disease, args.check)
