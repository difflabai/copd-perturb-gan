"""Verify the locked sparse views against measurements, and count what is still unknown."""

import argparse
import hashlib
import json
import sys
from itertools import combinations
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from audit import inspect_pair, match, read_plates
from common import MODELS, PINS, SEEDS, fingerprint, load, publish, same, source
from coverage_inputs import FIXED, OUT, PANEL, UNRESOLVED
from coverage_scores import (
    MAIN,
    OUTCOME,
    ROUND,
    SEED,
    TRIALS,
    estimates,
    params,
    subset,
)
from response import REF, columns

BOTH = SEEDS + REF


def locked(d):
    folder = OUT / d
    pin = json.loads((folder / "lock.json").read_text())
    if len(pin) != 9:
        raise ValueError("Missing hashes")
    for f, stamp in pin.items():
        path = (
            OUT
            if f in ("design.csv", "parents.csv", "reference_samples.csv")
            else folder
        ) / f
        if fingerprint(path) != stamp:
            raise ValueError("Predictions changed")
    return load(folder / "ranks.csv")


def target(d, t, cut, available, growth):
    import features

    if not t.fold.lt(0).all() or t.empty:
        raise ValueError("Empty or training roster")
    # -2 is a listed, held-out drug without the old archive of predictions.
    # features.target checks fold -1 as the flag for listed drugs.
    results = features.target(t.assign(status="entered", fold=-1), False)
    u = t.merge(results, on="key", validate="1:1")
    for r in u.itertuples():
        if (r.low_plates, r.high_plates) != (r.available_low, r.available_high):
            raise ValueError("Target data changed")
    u["pass_direct"] = u.minimum.gt(cut.direct)
    u["pass_generated"] = u.generated.gt(cut.separate)
    u["joint"] = u.pass_direct & u.pass_generated
    u["positive_target"] = u.minimum.gt(0)
    u["nearest_call"] = np.select(
        [
            u.low_growth.eq("warning") | u.high_growth.eq("warning"),
            u.low_growth.eq("clear") & u.high_growth.eq("clear"),
        ],
        ["warning", "clear"],
        default="unknown",
    )
    u["same_reading"] = u.low_anchor.notna() & u.low_anchor.eq(u.high_anchor)
    u["growth"] = u.nearest_call.mask(
        u.same_reading & u.nearest_call.eq("clear"), "unknown"
    )
    u["both"] = u.joint & u.within & u.growth.eq("clear")
    annotations = []
    for r in u.itertuples():
        status, _ = match(growth[r.key], r.low, r.high, r.free_peak)
        z = inspect_pair(
            r.low, r.high, {k: available[(r.key, k)] for k in (r.low, r.high)}, cut
        )
        if z["new"] or (z["direct_open"], z["generated_open"]) != (
            r.pass_direct,
            r.pass_generated,
        ):
            raise ValueError("Stored miss or hit changed")
        annotations.append(
            {
                "nearby_warning": status["warning"],
                "clear_screens": status["clear_screens"],
                "distinct_screens": status["distinct_screens"],
                "under_peak": status["under_peak"],
            }
        )
    return pd.concat([u, pd.DataFrame(annotations)], axis=1)


def gaps(t, cut, available, growth):
    table = []
    for r in t.itertuples():
        levels = {
            v: available[r.key, v] for v in (r.low, r.high) if (r.key, v) in available
        }
        cov = inspect_pair(r.low, r.high, levels, cut)
        if (cov["low_plates"], cov["high_plates"]) != (
            r.available_low,
            r.available_high,
        ):
            raise ValueError(f"Recheck material {r.key}")
        status, _ = match(growth[r.key], r.low, r.high, r.free_peak)
        table.append({**cov, **status})
    return pd.concat([t.reset_index(drop=True), pd.DataFrame(table)], axis=1)


def corr(x, y):
    # A score can have ties within a family resample. Return missing for constants.
    a = rankdata(x, axis=0)
    b = rankdata(y)
    a -= a.mean(axis=0)
    b -= b.mean()
    norm = np.linalg.norm(a, axis=0) * np.linalg.norm(b)
    return np.divide(a.T @ b, norm, out=np.full(a.shape[1], np.nan), where=norm > 0)


def ci(draws):
    x = draws[np.isfinite(draws)]
    return (*np.quantile(x, [0.025, 0.975]), len(x)) if len(x) else (np.nan, np.nan, 0)


def evaluate(d, t, tag):
    from evaluate import family_draws

    y = t.minimum.to_numpy()
    x = t[MODELS].to_numpy()
    point = corr(x, y)
    res = np.stack(
        [corr(x[index], y[index]) for index in family_draws(t.family.to_numpy())]
    )
    rows = []
    for i, rule in enumerate(MODELS):
        winners = t.sort_values([rule, "key"], ascending=[False, True]).head(10)
        low, high, n = ci(res[:, i])
        row = {
            "disease": d,
            "panel": tag,
            "method": rule,
            "drugs": len(t),
            "families": t.family.nunique(),
            "places": len(winners),
            "hits": int(t.pass_direct.sum()),
            "found": int(winners.pass_direct.sum()),
            "confirmed_both": int(winners.both.sum()),
            "warning": int(winners.growth.eq("warning").sum()),
            "unknown": int(winners.growth.eq("unknown").sum()),
            "nearby_warning": int(winners.nearby_warning.sum()),
            "extra": int(winners.panel.eq(PANEL).sum()),
            "repeat_families": winners[winners.pass_direct].family.nunique(),
            "rho": point[i],
            "low": low,
            "high": high,
            "draws": n,
        }
        if rule in SEEDS:
            for base in REF:
                j = MODELS.index(base)
                delta = point[i] - point[j]
                a, b, k = ci(res[:, i] - res[:, j])
                row.update(
                    {
                        base + " gain": delta,
                        base + " low": a,
                        base + " high": b,
                        base + " draws": k,
                    }
                )
        rows.append(row)
    return pd.DataFrame(rows)


def advance(s):
    t = s.set_index("method")
    pg = t.loc[SEEDS]
    ref = t.loc[REF]
    tests = {
        "families": bool(t.families.min() >= 30),
        "rank": bool(pg[[b + " low" for b in REF]].gt(0).all().all()),
        "hit_gain": bool(pg.found.min() >= 2 + ref.found.max()),
        "warnings": bool(pg.warning.max() <= ref.warning.min()),
        "repeat_families": bool(pg.repeat_families.min() >= 2),
    }
    return {"checks": tests, "advance": all(tests.values())}


def sensitivity(d, frame, keys, views):
    from evaluate import family_draws

    t = frame.sort_values("key", ignore_index=True)
    if t.key.tolist() != keys or not t.panel.eq(MAIN).all():
        raise ValueError("Target alignment")
    x = t[MODELS].to_numpy()
    y = t.minimum.to_numpy()
    hit = t.pass_direct.to_numpy()

    # Keys are sorted before a stable sort, including any ties after thinning.
    def selected(scores):
        return np.argsort(-scores, axis=0, kind="stable")[:10]

    target = selected(x)
    old = corr(x, y)
    families = family_draws(t.family.to_numpy())
    ids = np.random.default_rng(SEED + 17).integers(0, TRIALS, len(families))
    results = []
    paths = []
    for k, choice in views.items():
        rho = np.array([corr(z, y) for z in choice])
        picks = np.stack([selected(z) for z in choice])
        hits = hit[picks].sum(axis=1)
        common = (picks[:, :, None, :] == target[None, None, :, :]).any(axis=2)
        overlap = common.sum(axis=1)
        same_hit = (common & hit[picks]).sum(axis=1)
        draws = []
        for j, idx in zip(ids, families, strict=True):
            z = corr(np.column_stack([choice[j, idx], x[idx]]), y[idx])
            draws.append(z[: len(MODELS)] - z[len(MODELS) :])
        boot = np.asarray(draws)
        for i, rule in enumerate(MODELS):
            base_hits = int(hit[target[:, i]].sum())
            r = rho[:, i]
            low, high, n = ci(boot[:, i])
            lo, hi = np.nanquantile(r, [0.025, 0.975])
            results.append(
                {
                    "disease": d,
                    "references": k,
                    "method": rule,
                    "drugs": len(t),
                    "families": t.family.nunique(),
                    "original": old[i],
                    "thinned": np.nanmean(r),
                    "gain": np.nanmean(r) - old[i],
                    "low": low,
                    "high": high,
                    "draws": n,
                    "draw_low": lo,
                    "draw_high": hi,
                    "minimum": np.nanmin(r),
                    "maximum": np.nanmax(r),
                    "avg_overlap": overlap[:, i].mean(),
                    "old_hits": base_hits,
                    "avg_hits": hits[:, i].mean(),
                    "retained": same_hit[:, i].mean() / base_hits
                    if base_hits
                    else np.nan,
                    "meets": bool(low > -0.05 and t.family.nunique() >= 30),
                }
            )
            for j in range(TRIALS):
                paths.append(
                    {
                        "disease": d,
                        "references": k,
                        "method": rule,
                        "trial": j,
                        "rho": r[j],
                        "hits": hits[j, i],
                        "overlap": overlap[j, i],
                        "retained_hits": same_hit[j, i],
                    }
                )
    return pd.DataFrame(results), pd.DataFrame(paths)


def independent(d, root, make, t):
    lines = load(root / "paired_levels/cap_lines.csv.gz")
    lines = lines[lines.scope.eq("other projects")].copy()
    if lines.empty:
        return pd.DataFrame()
    lines["scope"] = "all"
    f = make.measures(lines).merge(
        columns(lines), on=["key", "low", "high"], validate="1:1"
    )
    w = params(d)
    f[MODELS] = estimates(f[w[0]].to_numpy(), w)
    j = f[["key", "low", "high", "n", *MODELS]].merge(
        t[["key", "family", "low", "high", "name", "minimum", "pass_direct"]],
        on=["key", "low", "high"],
        validate="1:1",
    )
    if len(j) != len(f):
        raise ValueError("Reference pairing")
    j.insert(0, "disease", d)
    return j


def labels(t, p):
    s = t[["key", "family", "name", "low", "high", "within", *MODELS]].sort_values(
        "key"
    )
    plate = p[p.key.isin(s.key) & p.pert_dose.isin([3.1, 6.3])].copy()
    plate["label"] = plate.rna_plate.str.extract(r"^CEGS001_(NPC\.[0-9]+)_24H_")[0]
    if (
        plate.label.isna().any()
        or plate.label.nunique() != 5
        or plate.controls.lt(4).any()
        or plate.adjusted_direct.isna().any()
    ):
        raise ValueError("Group or solvent identity")
    ids = ["key", "label", "pert_dose"]
    ag = plate.groupby(ids, as_index=False).agg(
        plates=("rna_plate", "size"),
        raw=("direct", "min"),
        adjusted=("adjusted_direct", "min"),
    )
    ag = ag[ag.plates.ge(2)]
    by = ag.groupby(["key", "label"], as_index=False).agg(
        levels=("pert_dose", "size"),
        plates=("plates", "sum"),
        raw=("raw", "min"),
        adjusted=("adjusted", "min"),
    )
    cases = by[by.levels.eq(2)].merge(s, on="key", validate="m:1")
    if cases.groupby("label").size().min() < 2:
        raise ValueError("No comparison")
    records = []
    for label, z in cases.groupby("label"):
        for outcome in ["raw", "adjusted"]:
            score = corr(z[MODELS].to_numpy(), z[outcome])
            for j, method in enumerate(MODELS):
                records.append(
                    {
                        "label": label,
                        "measure": outcome,
                        "method": method,
                        "n": len(z),
                        "families": z.family.nunique(),
                        "within": z.within.sum(),
                        "rho": score[j],
                    }
                )
    # Check the same drug pair across available labels. Different families only.
    pairs = []
    for a, b in combinations(s.itertuples(), 2):
        if a.family == b.family:
            continue
        j = cases[cases.key.eq(a.key)].set_index("label")
        k = cases[cases.key.eq(b.key)].set_index("label")
        m = j.index.intersection(k.index)
        for q in ["raw", "adjusted"]:
            delta = j.loc[m, q] - k.loc[m, q]
            eligible = delta.ne(0)
            n = eligible.sum()
            wins = delta.gt(0).sum()
            pairs.append(
                {
                    "a": a.key,
                    "b": b.key,
                    "name_a": a.name,
                    "name_b": b.name,
                    "within_both": bool(a.within and b.within),
                    "measure": q,
                    "labels": len(m),
                    "distinct": n,
                    "wins_a": wins,
                    "agree_pairs": int(
                        wins * (wins - 1) // 2 + (n - wins) * (n - wins - 1) // 2
                    ),
                    "total_pairs": int(n * (n - 1) // 2),
                    "unanimous": bool(n >= 2 and wins in (0, n)),
                }
            )
    return cases, pd.DataFrame(records), pd.DataFrame(pairs)


def run(d, check):
    root, make = source(d)
    # The earlier growth panel loads a different project-local audit.py.
    # Keep the local function bindings above and isolate its module lookup.
    with patch.dict(sys.modules):
        sys.modules.pop("audit", None)
        import growth_audit as module
    sys.modules["growth_audit"] = module
    growth_audit = module

    f = OUT / d
    scores = locked(d)
    choices = load(f / "choices.csv")
    design = load(OUT / "design.csv")
    design = design[design.disease.eq(d)].sort_values("key", ignore_index=True)
    cut, available, plates = read_plates(root)
    _, growth = growth_audit.gp.load()
    keys, sparse = subset(d)
    pin = json.loads((f / "draws.json").read_text())
    if (
        pin["keys"] != keys
        or {
            str(k): hashlib.sha256(v.round(10).tobytes()).hexdigest()
            for k, v in sparse.items()
        }
        != pin["rounded_10_places"]
    ):
        raise ValueError("Changed precomputed subsets")
    pending = gaps(design[design.panel.eq(UNRESOLVED)], cut, available, growth)
    test = scores[scores.panel.eq(UNRESOLVED)]
    pending = pending.merge(
        test,
        on=["key", "family", "n", "panel", "disease", "low", "high"],
        validate="1:1",
    )
    if len(pending) != len(test):
        raise ValueError("Unresolved key")
    publish(f / "gaps.csv", pending, check)
    obs = load(root / "paired_levels/outcomes.csv")
    orig = obs[obs.panel.eq(MAIN)]
    cols = [
        "key",
        "family",
        "name",
        "panel",
        "low",
        "high",
        "free_peak",
        "within",
        "minimum",
        "generated",
        "pass_direct",
        "pass_generated",
        "positive_target",
        "joint",
        "growth",
        "both",
        "nearby_warning",
    ]
    records = []
    analyses = []
    compare = [(OUTCOME, PANEL)]
    if d == "alz":
        compare.append((FIXED, FIXED))
    for comparison, tag in compare:
        added = target(d, design[design.panel.eq(tag)], cut, available, growth)
        prior = orig[cols] if tag == PANEL else None
        value = pd.concat([prior, added[cols]], ignore_index=True)
        selected = scores[scores.comparison.eq(comparison)]
        frame = selected.merge(
            value, on=["key", "family", "panel", "low", "high"], validate="1:1"
        )
        if len(frame) != len(value) or len(selected) != len(value):
            raise ValueError("Scores do not match target")
        record = choices[choices.comparison.eq(comparison)]
        teams = {}
        for method in MODELS:
            pred = frame.sort_values([method, "key"], ascending=[False, True]).head(10)
            teams[method] = pred.key.tolist()
            if record[record.model.eq(method)].key.tolist() != teams[method]:
                raise ValueError("List drift")
        output = evaluate(d, frame, comparison)
        analyses.append(output)
        publish(f / (tag + ".csv"), added, check)
        records.append(frame)
        if tag == PANEL:
            folder = root.parent / "rounds" / ROUND
            if teams != json.loads((folder / "picks.json").read_text()):
                raise ValueError("Registered lists")
            publish(
                folder / "outcomes.csv",
                pd.DataFrame(
                    {
                        "id": frame.key,
                        "outcome": np.where(frame.pass_direct, "pass", "fail"),
                    }
                ),
                check,
            )
            base = frame[frame.panel.eq(MAIN)]
            same(output.sort_values("method").drugs, len(frame))
            sens, draws = sensitivity(d, base, keys, sparse)
            publish(f / "sensitivity.csv", sens, check)
            publish(f / "trials.csv", draws, check)
            keep = independent(d, root, make, base)
            publish(f / "different_projects.csv", keep, check)
            decision = advance(output)
            decision["one_line"] = bool(
                sens[sens.references.eq(1) & sens.method.isin(BOTH)].meets.all()
            )
            decision["two_lines"] = bool(
                sens[sens.references.eq(2) & sens.method.isin(BOTH)].meets.all()
            )
            decision["sources"] = {
                name: fingerprint(root / name)
                for name in (
                    "individual_wells/levels.csv.gz",
                    "individual_wells/plates.csv.gz",
                    "paired_levels/outcomes.csv",
                    "paired_levels/cap_lines.csv.gz",
                    "repurpose/contrasts.csv.gz",
                    "individual_wells/cutoffs.csv",
                )
            }
            publish(f / "result.json", decision, check)
        else:
            for name, df in zip(
                ["labels", "agreements", "order"], labels(frame, plates), strict=True
            ):
                publish(f / ("cegs_" + name + ".csv"), df, check)
        print(
            d,
            comparison,
            len(frame),
            int(frame.pass_direct.sum()),
            int(frame.both.sum()),
            "new",
            int(added.pass_direct.sum()),
        )
    publish(f / "scores.csv", pd.concat(analyses, ignore_index=True), check)
    publish(f / "observed.csv", pd.concat(records, ignore_index=True), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.disease, a.check)
