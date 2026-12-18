"""Check predicted order inside a single outer fold, dose pair and cell triple."""

import argparse
import json

import numpy as np
import pandas as pd

from common import PINS, SEEDS, load, publish, same, scope
from family_fit import IDENT, MODELS, OUT, SPLITS, full, lock, paired
from family_panels import EXACT
from gemma_rank import ABLATE, BASE

N_BOOT = 2000
RANDOM = 20261218
FIELDS = ["panel", "key", "family", "fold", "low", "high"]
RULE = ["group", "direct_open"]
READ = ["first", "later_direct", "first_pg", "later_separate"]
AGAINST = [*BASE, "chance"]


def verify(d):
    f = OUT / d
    if lock(d) != json.loads((f / "lock.json").read_text()):
        raise ValueError("Predictions or inputs changed")
    joined = load(f / "predictions.csv")
    members = load(f / "members.csv")
    design = full(d)
    reconstructed = []
    for j in SPLITS:
        z = load(f / f"fold_{j}/features.csv")
        p = load(f / f"fold_{j}/predictions.csv")
        train = z[z.fold.ge(0)]
        test = z[z.fold.lt(0)]
        ids = set(design[design.fold.eq(j)].family)
        if (
            set(train.family) & ids
            or not set(test.family) <= ids
            or train.label.isna().any()
            or test.label.notna().any()
            or not train.groupby("family").fold.nunique().eq(1).all()
            or set(train.family) != set(design.family) - ids
            or not p.n.eq(3).all()
        ):
            raise ValueError("Family or outcome leakage")
        reconstructed.append(paired(p, j))
    v = pd.concat(reconstructed, ignore_index=True).sort_values(
        IDENT, ignore_index=True
    )
    if (
        not joined[FIELDS].equals(v[FIELDS])
        or len(joined.merge(members, on=FIELDS, validate="1:1")) != len(members)
        or len(members) != len(joined)
    ):
        raise ValueError("Panel changed")
    same(joined[MODELS], v[MODELS])
    return joined


def cutoff(a, j):
    if not (
        a.pert_dose.eq(10).all()
        and a.key.is_unique
        and set(a.fold) == set(SPLITS)
        and a.groupby("family").fold.nunique().eq(1).all()
    ):
        raise ValueError("Calibration input")
    t = a[a.fold.ne(j)]
    if not np.isfinite(t[["direct", "separate"]].to_numpy()).all():
        raise ValueError("Missing calibrator")
    return {
        "fold": j,
        "compounds": len(t),
        "families": t.family.nunique(),
        "direct_cut": max(0.05, np.quantile(t.direct, 0.9)),
        "generated_cut": max(0.05, np.quantile(t.separate, 0.9)),
    }


def measured(d, joined):
    root = scope(d)
    dev = load(root / "individual_wells/levels.csv.gz")
    co = load(root / "matched_cells/cohort.csv")
    cal = dev[dev.role.eq("development")].merge(
        co[["key", "family", "fold"]], on=["key", "family"], validate="1:1"
    )
    if len(cal) != dev.role.eq("development").sum():
        raise ValueError("Calibration coverage")
    check = load(root / "individual_wells/cutoffs.csv").set_index("view").cutoff
    same(
        [max(0.05, np.quantile(cal[k], 0.9)) for k in ("direct", "separate")],
        [check.direct, check.separate],
    )
    cuts = pd.DataFrame([cutoff(cal, j) for j in SPLITS])
    m = load(
        root / "wider_plates/levels.csv.gz",
        usecols=["key", "pert_dose", "plates", "held", *READ],
    )
    m = m[m.held.eq(0) & m.plates.ge(2)]
    base = joined.merge(
        cuts[["fold", "direct_cut", "generated_cut"]], on="fold", validate="m:1"
    )
    t = co[["key", "family", "fold", "name"]]
    if len(base.merge(t, on=["key", "family", "fold", "name"], validate="m:1")) != len(
        base
    ):
        raise ValueError("Unknown test family")
    for side in ("low", "high"):
        y = m.rename(
            columns={
                "pert_dose": side,
                **{k: side + "_" + k for k in ["plates", *READ]},
            }
        )
        base = base.merge(y.drop(columns="held"), on=["key", side], validate="m:1")
    direct = [s + "_" + k for s in ("low", "high") for k in READ[:2]]
    gen = [s + "_" + k for s in ("low", "high") for k in READ[2:]]
    if len(base) != len(joined) or not np.isfinite(base[direct + gen]).all().all():
        raise ValueError("Missing measurement")
    base["minimum"] = base[direct].min(axis=1)
    base["generated"] = base[gen].min(axis=1)
    base["hit"] = base.minimum.gt(base.direct_cut)
    base["generated_hit"] = base.generated.gt(base.generated_cut)
    return cuts, base.sort_values(IDENT, ignore_index=True)


def matched_pairs(frame):
    # Always pair within a panel and prediction fold. A repeat panel may have
    # overlapping membership. Never combine that with the pairwise denominator.
    if (
        frame.duplicated(["panel", "family"]).any()
        or frame.groupby("family").fold.nunique().max() != 1
        or frame.groupby("panel")[["low", "high"]].nunique().max().max() != 1
    ):
        raise ValueError("Noncomparable pairs")
    left = []
    right = []
    for _, a in frame.groupby(["panel", "fold"]):
        i, j = np.triu_indices(len(a), 1)
        left.extend(a.index.to_numpy()[i])
        right.extend(a.index.to_numpy()[j])
    a = frame.loc[left].reset_index(drop=True)
    b = frame.loc[right].reset_index(drop=True)
    if a.family.eq(b.family).any() or not a[["panel", "fold", "low", "high"]].equals(
        b[["panel", "fold", "low", "high"]]
    ):
        raise ValueError("Pair leakage")
    y = np.sign(a.minimum.to_numpy() - b.minimum.to_numpy())
    pred = np.sign(a[MODELS].to_numpy() - b[MODELS].to_numpy())
    credit = 0.5 + 0.5 * y[:, None] * pred
    # A 0.5 tie on a pair with a sole hit receives half the hit.
    sole = a.hit.ne(b.hit)
    if not (a.hit.to_numpy()[sole] == (y[sole] > 0)).all() or (sole & (y == 0)).any():
        raise ValueError("Inconsistent cutoff")
    info = a[["panel", "fold", "low", "high"]].assign(
        first=a.key,
        second=b.key,
        family_a=a.family,
        family_b=b.family,
        order=y,
        sole_hit=sole,
        either_hit=a.hit | b.hit,
        both_hit=a.hit & b.hit,
    )
    return pd.concat([info, pd.DataFrame(credit, columns=MODELS)], axis=1)


def draws(frame, n=N_BOOT):
    # One count matrix for the entire study. Reuse it for every question.
    ids = frame[["fold", "family"]].drop_duplicates().sort_values(["fold", "family"])
    if not ids.family.is_unique:
        raise ValueError("Mixed folds")
    rng = np.random.default_rng(RANDOM)
    matrices = []
    for _, g in ids.groupby("fold", sort=True):
        matrices.append(rng.multinomial(len(g), np.full(len(g), 1 / len(g)), size=n))
    return ids.family.tolist(), np.column_stack(matrices)


def limits(x):
    good = x[np.isfinite(x)]
    if not len(good):
        return {"lo": np.nan, "hi": np.nan, "draws": 0}
    lo, hi = np.quantile(good, [0.025, 0.975])
    return {"lo": lo, "hi": hi, "draws": len(good)}


def accuracy(g, index, multiplicity):
    a = g[g.order.ne(0)]
    if not len(a):
        return np.full((len(multiplicity) + 1, len(MODELS)), np.nan)
    values = a[MODELS].to_numpy()
    w = (
        multiplicity[:, index.get_indexer(a.family_a)]
        * multiplicity[:, index.get_indexer(a.family_b)]
    )
    totals = w.sum(axis=1)
    out = np.full((len(multiplicity) + 1, len(MODELS)), np.nan)
    good = totals > 0
    out[0] = values.mean(axis=0)
    out[1:][good] = (w[good] @ values) / totals[good, None]
    return out


def weighted(samples, weights):
    # Require the same questions to be answerable in each usable draw.
    return np.average(np.stack(samples, axis=0), axis=0, weights=weights)


def details(t, stats):
    valid = t[t.order.ne(0)]
    out = {
        "pairs": len(t),
        "usable": len(valid),
        "either": int(t.either_hit.sum()),
        "single": int(t.sole_hit.sum()),
        "both": int(t.both_hit.sum()),
    }
    alone = valid[valid.sole_hit]
    rows = []
    for i, name in enumerate(MODELS):
        value = valid[name].mean()
        if stats is not None:
            same(value, stats[0, i])
        rows.append(
            {
                **out,
                "method": name,
                "accuracy": value,
                "correct": valid[name].sum(),
                "found_single": alone[name].sum(),
                "single_rate": alone[name].mean(),
                **(limits(stats[1:, i]) if stats is not None else {}),
            }
        )
    return rows


def delta_table(values, info):
    cols = {m: i for i, m in enumerate(MODELS)}
    extra = dict(zip(SEEDS, ABLATE, strict=True))
    tests = []
    for name, ref in [
        *((m, k) for m in SEEDS for k in [*AGAINST, extra[m]]),
        *((m, "chance") for m in MODELS if m not in SEEDS),
        *(
            (m, "Direct ridge")
            for m in MODELS
            if m not in SEEDS and m != "Direct ridge"
        ),
    ]:
        a = values[:, cols[name]]
        b = values[:, cols[ref]] if ref != "chance" else np.full(len(a), 0.5)
        diff = a - b
        ci = limits(diff[1:])
        tests.append(
            {
                **info,
                "method": name,
                "reference": ref,
                "gain": diff[0],
                **ci,
                "passes": bool(
                    np.isfinite(diff[0])
                    and ci["lo"] > 0
                    and (diff[0] > 0 if ref == "chance" else diff[0] >= 0.05)
                ),
            }
        )
    return tests


def compare(d, t, measurements, questions):
    # Bootstrap shared families, not independent drug pairs. Count an exact
    # panel once for computation and reweight for its number of questions.
    ids, multi = draws(measurements)
    idx = pd.Index(ids)
    folds = []
    panels = []
    scores = []
    gains = []
    decision = []
    values = {}
    for pid, g in t.groupby("panel"):
        if not set(g.family_a).union(g.family_b) <= set(ids):
            raise ValueError("Unknown family")
        values[pid] = accuracy(g, idx, multi)
        target = measurements[measurements.panel.eq(pid)]
        meta = {
            "disease": d,
            "panel": pid,
            "families": len(target),
            "hits": int(target.hit.sum()),
            "generated_hits": int(target.generated_hit.sum()),
        }
        for row in details(g, values[pid]):
            panels.append({**meta, **row})
        for j in SPLITS:
            x = g[g.fold.eq(j)]
            u = target[target.fold.eq(j)]
            for row in details(x, None):
                folds.append(
                    {
                        **meta,
                        "fold": j,
                        "families": len(u),
                        "hits": int(u.hit.sum()),
                        "generated_hits": int(u.generated_hit.sum()),
                        **row,
                    }
                )
    panelset = questions[questions.panel.notna()]
    if set(panelset.panel) != set(values):
        raise ValueError("Missing test panel")
    for (name, opened), q in panelset.groupby(RULE, sort=True):
        counts = q.groupby("panel").size()
        m = measurements[measurements.panel.isin(counts.index)]
        edges = t[t.panel.isin(counts.index) & t.order.ne(0)]
        hit = m[m.hit]

        def unique(z, cols):
            x = z.copy()
            pairs = np.sort(x[cols].to_numpy(dtype=str), axis=1)
            return len(pd.DataFrame(pairs).drop_duplicates())

        meta = {
            "disease": d,
            "group": name,
            "direct_open": bool(opened),
            "questions": len(q),
            "panels": len(counts),
            "compounds": m.key.nunique(),
            "families": m.family.nunique(),
            "compound_amount_pairs": len(m.drop_duplicates(["key", "low", "high"])),
            "compounds_passing": hit.key.nunique(),
            "families_passing": hit.family.nunique(),
            "distinct_compound_comparisons": unique(edges, ["first", "second"]),
            "distinct_family_comparisons": unique(edges, ["family_a", "family_b"]),
            "distinct_experiments": len(
                edges.drop_duplicates(["first", "second", "low", "high"])
            ),
            "comparisons": len(edges),
            "pairs_single": int(edges.sole_hit.sum()),
        }
        for label, weight in [
            ("question", counts.to_numpy()),
            ("panel", np.ones(len(counts))),
        ]:
            obs = weighted([values[p] for p in counts.index], weight)
            info = {**meta, "weight": label}
            for i, method in enumerate(MODELS):
                scores.append(
                    {
                        **info,
                        "method": method,
                        "accuracy": obs[0, i],
                        **limits(obs[1:, i]),
                    }
                )
            diffs = delta_table(obs, info)
            gains.extend(diffs)
            focus = [
                s for s in diffs if s["method"] in SEEDS and s["reference"] in AGAINST
            ]
            remove = [
                s for s in diffs if s["method"] in SEEDS and s["reference"] in ABLATE
            ]
            if len(focus) != len(SEEDS) * len(AGAINST) or len(remove) != len(SEEDS):
                raise ValueError("Absent controls")
            useful = all(s["passes"] for s in focus)
            decision.append(
                {
                    **info,
                    "primary": bool(name == EXACT and opened and label == "question"),
                    "ordering": useful,
                    "credit_cellgemma": useful and all(s["passes"] for s in remove),
                }
            )
    return {
        "folds": pd.DataFrame(folds),
        "panels": pd.DataFrame(panels),
        "scores": pd.DataFrame(scores),
        "gains": pd.DataFrame(gains),
        "decision": pd.DataFrame(decision),
    }


def run(d, check):
    predictions = verify(d)
    cuts, data = measured(d, predictions)
    t = matched_pairs(data)
    q = load(OUT / d / "questions.csv")
    results = compare(d, t, data, q)
    for name, table in {
        "cutoffs": cuts,
        "observed": data,
        "pairs": t,
        **results,
    }.items():
        publish(OUT / d / (name + ".csv"), table, check)
    print(
        d,
        len(t),
        "pairs",
        data.hit.sum(),
        "passes by panel",
        results["decision"].ordering.sum(),
        "ordering criteria met",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.disease, args.check)
