"""Join later responses to the already published choices. Never use them to re-rank."""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd

# isort: off
from refit import HERE, TASKS, home, inventory, read, save
from membership import place
from select_extra import SLOTS, REPEAT, RUNS

GROWTH = ["panel", "secondary_0.625", "secondary_2.5", "secondary_10.0"]


def locked(d):
    root = home(d)
    manifest = json.loads((root / "lock.json").read_text())
    if set(manifest) != {
        "signals.csv.gz",
        "training.csv",
        "index.csv",
        "choices.csv.gz",
    }:
        raise ValueError("Unexpected selection manifest")
    for k, h in manifest.items():
        if hashlib.sha256((root / k).read_bytes()).hexdigest() != h:
            raise ValueError("Selection changed")
    index = read(root / "index.csv")
    for key in ("index", "id", "inchi"):
        if index.duplicated(["cohort", key]).any():
            raise ValueError("Duplicate lookup")
    return index, read(root / "choices.csv.gz")


def indicators(o, d):
    if o.warning.dtype != bool or not set(o.outcome) <= {"pass", "fail", "unknown"}:
        raise ValueError("Unadjudicated")
    a = pd.DataFrame(
        {
            "hits": o.outcome.eq("pass"),
            "warnings": o.warning,
            "unknown": o.outcome.eq("unknown"),
        },
        index=o.index,
    )
    if d == "osteo":
        a["late_mts"] = o.mts14.lt(0.7)
        a["low_alp"] = o.alp.le(0.7)
        a["missing_alp"] = o.alp.isna()
        a["high_alp_low_mts"] = o.alp.gt(1) & a.late_mts
        a["stable_discordance"] = o.alp_low_both.gt(1) & o.mts14_high_both.lt(0.7)
        a["stable_hit"] = o.bound_low_both.eq("pass")
    for c in GROWTH:
        a[c + "_usable"] = o[c].notna()
        a[c + "_low"] = o[c].lt(0.8)
    return a.astype(int)


def responses(t, d):
    p = place(d)
    q = t[t.study.eq(d)].copy()
    v = (
        read(p / "function/measured.csv")
        .set_index("id", verify_integrity=True)
        .loc[q.id]
        .copy()
    )
    np.testing.assert_array_equal(v.inchi, q.inchi)
    v["group"] = q.group.to_numpy()
    cols = ["inchi", "compound", "group", "outcome", "warning"]
    if d == "osteo":
        original = (
            read(p.parent / "morphology/responses.csv")
            .set_index("number", verify_integrity=True)
            .loc[v.number]
        )
        v["mts14_high_both"] = pd.to_numeric(
            original.mts14_high_both, errors="raise"
        ).to_numpy()
        if not v.mts14_high_both.ge(v.mts14).all():
            raise ValueError("Missing or mismatched reading interval")
        v["alp"] = pd.to_numeric(v.alp.replace("", np.nan), errors="raise")
        v["alp_low_both"] = pd.to_numeric(
            v.alp_low_both.replace("", np.nan), errors="raise"
        )
        np.testing.assert_allclose(v.mts0, q.initial_value, atol=1e-12)
        cols += [
            "alp",
            "mts0",
            "mts14",
            "bound_low_both",
            "alp_low_both",
            "mts14_high_both",
        ]
    g = read(HERE / "growth.csv")
    g = g[g.study.eq(d)].set_index("id", verify_integrity=True).loc[q.id]
    np.testing.assert_array_equal(g.inchi, v.inchi)
    v = v[cols].copy()
    for c in GROWTH:
        v[c] = pd.to_numeric(g[c].replace("", np.nan), errors="raise")
    return v


def validate(z, n):
    if (
        z.ndim != 2
        or not z.size
        or not np.issubdtype(z.dtype, np.integer)
        or z.min() < 0
        or z.max() >= n
        or z.shape[1] != 5
        or (np.diff(np.sort(z, axis=1), axis=1) == 0).any()
    ):
        raise ValueError("Invalid slots")


def compare(q, t, cohort, study):
    metrics = indicators(t, study)
    table = metrics.to_numpy()
    records = []
    data = {}
    freq = {}
    for (name, mode), x in q.groupby(["method", "mode"], sort=True):
        z = x.sort_values("population")
        ids = z[SLOTS].to_numpy()
        validate(ids, len(t))
        score = table[ids].sum(1)
        record = {
            "cohort": cohort,
            "method": name,
            "mode": mode,
            "draws": len(z),
            "pool": len(t),
        }
        if name in REPEAT:
            if not np.array_equal(z.population, np.sort(RUNS)):
                raise ValueError("Missing controls")
            data[name, mode] = score
            freq[name, mode] = np.bincount(ids.ravel(), minlength=len(t))
        else:
            if len(z) != 1:
                raise ValueError("Multiple fixed picks")
            record["chosen"] = " | ".join(t.index[ids[0]])
        records.append(
            dict(**record, **dict(zip(metrics.columns, score.mean(0), strict=True)))
        )
    delta = []
    by = []
    for method in REPEAT:
        population = data[method, "full"] - data[method, "no_state"]
        weights = freq[method, "full"] - freq[method, "no_state"]
        if weights.sum() != 0:
            raise ValueError("Unequal budgets")
        impacts = metrics.mul(weights, axis=0)
        part = impacts.groupby(t.group).sum()
        np.testing.assert_array_equal(part.sum(), population.sum(0))
        for j, k in enumerate(metrics):
            change = population[:, j]
            remaining = (change.sum() - part[k]) / len(change)
            delta.append(
                {
                    "cohort": cohort,
                    "method": method,
                    "metric": k,
                    "total": int(table[:, j].sum()),
                    "delta": change.mean(),
                    "lower": (change < 0).sum(),
                    "equal": (change == 0).sum(),
                    "higher": (change > 0).sum(),
                    "drop_min": remaining.min(),
                    "drop_max": remaining.max(),
                }
            )
        by.append(
            t.reset_index().assign(
                cohort=cohort,
                method=method,
                selected=freq[method, "full"],
                without=freq[method, "no_state"],
                difference=weights,
            )
        )
    return pd.DataFrame(records), pd.DataFrame(delta), pd.concat(by, ignore_index=True)


def run(d, t, write):
    index, picks = locked(d)
    results = responses(t, d)
    if set(index.cohort) != set(picks.cohort):
        raise ValueError("Missing comparison")
    groups = []
    for k, r in index.groupby("cohort", sort=False):
        np.testing.assert_array_equal(r["index"], np.arange(len(r)))
        v = results.loc[r.id]
        np.testing.assert_array_equal(v.inchi, r.inchi)
        q = picks[picks.cohort.eq(k)].copy()
        groups.append(compare(q, v, k, d))
    a, b, c = [pd.concat(g, ignore_index=True) for g in zip(*groups, strict=True)]
    for fname, doc in [("scores.csv", a), ("effects.csv", b), ("selections.csv.gz", c)]:
        save(home(d) / fname, doc, write)
    print(d, flush=True)
    print(
        b[(b.metric.isin(["hits", "warnings", "panel_low"])) & b.method.eq("Gaussian")][
            ["cohort", "metric", "total", "delta", "drop_min", "drop_max"]
        ]
        .round(3)
        .to_string(index=False),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    t = inventory()
    for d in TASKS:
        run(d, t, args.write)
