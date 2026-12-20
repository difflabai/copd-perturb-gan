"""Score locked response profiles against measured RNA at the same dose within each series."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import control_choices as a
from control_choices import HB, ROUND, SERIES, STATES, c, save, unit
from control_inputs import b, read

BOOT = 10000
SEED = 20122026
GEN = "generated"
PLUS = HB + " " + GEN
MODEL = [*STATES, "Repeat", "Self", "Null"]
SCOPE = ["All", "No neural matches"]
METRIC = ["Mean", "First", "Second", "Counts", "Cosine", "Remove shared", "Magnitude"]


def measurements(h, t, g):
    ids, x, genes = b.archive(h)
    t0, mats = b.matrix(h, x, True)
    info, weights = b.average_layout(t0, ids, b.TARGET)
    axis = pd.Index(genes).str.upper()
    if not axis.is_unique or not g.gene.is_unique or not g.gene.isin(axis).all():
        raise ValueError("Wrong gene axis")
    design = pd.MultiIndex.from_product([t.id, b.REPS], names=["id", "replicate"])
    positions = pd.MultiIndex.from_frame(info[["id", "replicate"]]).get_indexer(design)
    if (
        (positions < 0).any()
        or not t0.cell_id.eq(b.TARGET).all()
        or set(t0.replicate) != {1, 2}
    ):
        raise ValueError("Missing observation")
    selection = weights[positions]
    if selection[:, t0.vehicle].any() or not np.allclose(selection.sum(1), 1):
        raise ValueError("Reference used as treatment")
    u = ids.set_index("id", verify_integrity=True).loc[t.id]
    for k in ["series", "name", "dose_uM"]:
        np.testing.assert_array_equal(t[k], u[k])
    loc = axis.get_indexer(g.gene)
    # A raw-count sensitivity removes CPM normalization and the logarithm.
    import h5py

    with h5py.File(h, "r") as f:
        counts = f["layers/counts"][t0.archive_row.to_numpy(), :].astype(float)
    np.testing.assert_array_equal(counts.sum(1), t0.total)

    def contrasts(y):
        d = selection @ b.subtract(t0, y[:, loc], "library")
        return d.reshape(len(t), 2, len(g))

    reps = contrasts(mats["log"])
    raw = contrasts(counts)
    return reps, raw


def pairs(t):
    if (
        not t.index.equals(pd.RangeIndex(len(t)))
        or not t.id.is_unique
        or t.family.eq("").any()
    ):
        raise ValueError("Misaligned assays")
    i, j = np.triu_indices(len(t), k=1)
    u = (
        (t.series.to_numpy()[i] == t.series.to_numpy()[j])
        & (t.family.to_numpy()[i] != t.family.to_numpy()[j])
        & (t.dose_uM.to_numpy()[i] == t.dose_uM.to_numpy()[j])
    )
    i, j = i[u], j[u]
    return pd.DataFrame(
        {
            "left": i,
            "right": j,
            "drug": t.id.iloc[i].to_numpy(),
            "other": t.id.iloc[j].to_numpy(),
            "series": t.series.to_numpy()[i],
            "dose": t.dose_uM.to_numpy()[i],
            "novel": ~(t.overlap.to_numpy()[i] | t.overlap.to_numpy()[j]),
        }
    )


def project(x, series):
    # Independently estimate one common direction in the other series for each space.
    out = np.empty_like(x)
    for k in SERIES:
        keep = series == k
        direction = unit(x[~keep].mean(0))
        out[keep] = x[keep] - np.outer(x[keep] @ direction, direction)
    return out


def change(x, y, metric, series):
    if metric == "Cosine":
        return unit(x, True), unit(y, True)
    if metric == "Magnitude":
        return tuple(np.linalg.norm(u, axis=1)[:, None] for u in [x, y])
    if metric == "Remove shared":
        return project(x, series), project(y, series)
    return x, y


def credits(u, x, y):
    i, j = u.left.to_numpy(), u.right.to_numpy()
    if x.shape != y.shape or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Invalid vectors")
    return (1 + np.sign(np.einsum("ij,ij->i", x[i] - x[j], y[i] - y[j]))) / 2


def roll(t, rng):
    a = np.arange(len(t))
    for ix in t.groupby(["series", "dose_uM"], sort=True).indices.values():
        a[ix] = rng.permutation(ix)
    return a


def predict(t, index, v, reps, raw, u):
    series = t.series.to_numpy()
    observed = reps.mean(1)
    output = []
    n = len(u)
    for state in STATES:
        delta = a.extract(index, v, t, state)
        for i, method in enumerate(a.METHODS):
            for metric in METRIC:
                y = {
                    "First": reps[:, 0],
                    "Second": reps[:, 1],
                    "Counts": raw.mean(1),
                }.get(metric, observed)
                w = credits(u, *change(delta[:, i], y, metric, series))
                output.append((state, method, metric, w))
    for metric in ["Mean", "Counts", "Cosine", "Remove shared", "Magnitude"]:
        p = raw if metric == "Counts" else reps
        x, y = change(p[:, 0], p[:, 1], metric, series)
        output.append(("Repeat", "Full", metric, credits(u, x, y)))
    output.append(("Self", "Full", "Mean", credits(u, observed, observed)))
    output.append(
        ("Null", "Full", "Mean", credits(u, np.zeros_like(observed), observed))
    )
    v = np.stack([p[3] for p in output], axis=1)
    if v.shape[0] != n or not np.all(v[:, -2] == 1) or not np.all(v[:, -1] == 0.5):
        raise ValueError("Failed perfect or null swap")
    columns = pd.DataFrame(
        [k[:3] for k in output], columns=["state", "method", "metric"]
    )
    return columns, v


def aggregate(u, v, weights):
    by = []
    for k in SERIES:
        group = u.series.eq(k).to_numpy()
        if not group.any():
            raise ValueError("No comparable drugs")
        w = weights[:, group]
        denom = w.sum(1, keepdims=True)
        by.append(
            np.divide(
                w @ v[group],
                denom,
                where=denom > 0,
                out=np.full((len(w), v.shape[1]), np.nan),
            )
        )
    return (by[0] + by[1]) / 2, by


def resample(t, u, v, n=BOOT):
    names, code = np.unique(t.family, return_inverse=True)
    rng = np.random.default_rng(SEED)
    freq = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=n)
    i, j = code[u.left], code[u.right]
    all_scores = []
    for start in range(0, n, 256):
        f = freq[start : start + 256]
        values, _ = aggregate(u, v, (f[:, i] * f[:, j]).astype(float))
        all_scores.append(values)
    w = np.vstack(all_scores)
    return w[np.isfinite(w).all(1)]


def compare(t, p, keys, v, n=BOOT):
    tables = []
    for sub in SCOPE:
        take = p.novel.to_numpy() if sub == SCOPE[1] else np.ones(len(p), bool)
        tt = t.loc[~t.overlap].reset_index(drop=True) if sub == SCOPE[1] else t
        u = pairs(tt)
        if not np.array_equal(
            u[["drug", "other"]].to_numpy(), p.loc[take, ["drug", "other"]].to_numpy()
        ):
            raise ValueError("Changed nonoverlap pairs")
        block = v[take]
        means, both = aggregate(u, block, np.ones((1, len(u))))
        dose = np.stack(
            [
                block[idx].mean(0)
                for idx in u.groupby(["series", "dose"], sort=True).indices.values()
            ]
        ).mean(0)
        w = resample(tt, u, block, n)
        if len(w) < 0.9 * n:
            raise ValueError("Too few resamples")
        lo, hi = np.quantile(w, [0.025, 0.975], axis=0)
        summary = keys.assign(
            subset=sub,
            conditions=len(tt),
            represented=len(set(u.drug) | set(u.other)),
            families=tt.family.nunique(),
            pairs=len(u),
            strata=u.groupby(["series", "dose"]).ngroups,
            draws=len(w),
            correct=means[0],
            low=lo,
            high=hi,
            by_dose=dose,
            **{k: z[0] for k, z in zip(SERIES, both, strict=True)},
        )
        for ref, label in [(GEN, "lung"), (HB, "control"), (c.A549, "a549")]:
            loc = {
                (r.method, r.metric): r.Index
                for r in keys[keys.state.eq(ref)].itertuples()
            }
            idx = np.array([loc[(r.method, r.metric)] for r in keys.itertuples()])
            lo, hi = np.quantile(w - w[:, idx], [0.025, 0.975], axis=0)
            summary[label] = means[0] - means[0, idx]
            summary[label + "_low"] = lo
            summary[label + "_high"] = hi
        tables.append(summary)
    return pd.concat(tables, ignore_index=True)


def gate(result, method):
    t = result[(result.method == method) & (result.metric == "Mean")].set_index(
        ["subset", "state"], verify_integrity=True
    )
    row = t.loc[("All", HB)]
    yes = bool(
        row.correct >= 0.55
        and row.low > 0.5
        and min(row[k] for k in SERIES) > 0.5
        and row.lung_low > 0
        and t.loc[(SCOPE[1], HB)].lung > 0
    )
    return {
        "transfer": yes,
        "specific": bool(yes and row.a549_low > 0 and t.loc[("All", c.OTHER)].lung > 0),
        "generated_addition": bool(t.loc[("All", PLUS)].control_low > 0),
    }


def shuffle(t, u, index, v, reps, n=1000):
    rng = np.random.default_rng(SEED + 1)
    obs = reps.mean(1)
    k = [HB, GEN, c.A549, PLUS]
    matrices = np.stack([a.extract(index, v, t, q)[:, 0] @ obs.T for q in k])
    i, j = u.left.to_numpy(), u.right.to_numpy()
    records = []
    for _ in range(n):
        ids = roll(t, rng)
        r = (
            matrices[:, i, ids[i]]
            + matrices[:, j, ids[j]]
            - matrices[:, i, ids[j]]
            - matrices[:, j, ids[i]]
        )
        s, _ = aggregate(u, ((1 + np.sign(r)) / 2).T, np.ones((1, len(u))))
        records.append(s[0])
    return pd.DataFrame(records, columns=k)


def shortlists(t, picks):
    x = (
        read(b.OUT / "checks.csv")
        .set_index("id", verify_integrity=True)
        .loc[t.id]
        .copy()
    )
    for k in ["name", "series", "dose_uM"]:
        np.testing.assert_array_equal(t[k], x[k])
    selection = []
    for state in STATES:
        for i, method in enumerate(a.METHODS):
            ids = picks[a.line(state, i)]
            if len(set(ids)) != 10:
                raise ValueError("Short list")
            selection.append(
                x.loc[ids]
                .reset_index()
                .assign(state=state, method=method, rank=np.arange(1, 11))
            )
    out = pd.concat(selection, ignore_index=True)
    counts = (
        out.assign(
            covered=out.blood_check.eq("within"),
            tested=out.growth_key.ne(""),
            warning=out.growth_warning.astype(str).isin(["True", "1", "1.0"]),
        )
        .groupby(["state", "method"], sort=True)[
            [
                "direct_both",
                "joint",
                "processing",
                "stable",
                "two_levels",
                "covered",
                "tested",
                "warning",
            ]
        ]
        .sum()
        .reset_index()
    )
    return (
        out,
        counts,
        pd.DataFrame({"id": t.id, "outcome": np.where(x.direct_both, "pass", "fail")}),
    )


def run(h, check):
    t, g, index, v, picks = a.locked()
    reps, raw = measurements(h, t, g)
    u = pairs(t)
    keys, values = predict(t, index, v, reps, raw, u)
    summary = compare(t, u, keys, values)
    decisions = {k: gate(summary, k) for k in a.METHODS}
    decisions["consistent"] = decisions["Full"] == decisions["Cached"]
    shuffled = shuffle(t, u, index, v, reps)
    frame = pd.concat(
        [u, pd.DataFrame(values, columns=keys.agg(" / ".join, axis=1))], axis=1
    )
    selection, counts, outcome = shortlists(t, picks)
    for k, z in [
        ("summary.csv", summary),
        ("decisions.json", decisions),
        ("pairs.csv.gz", frame),
        ("shuffle.csv.gz", shuffled),
        ("results.csv", selection),
        ("ten.csv", counts),
        (ROUND / "outcomes.csv", outcome),
    ]:
        save(k, z, check)
    print(len(u), decisions, flush=True)
    print(
        summary[
            summary.subset.eq("All")
            & summary.method.eq("Full")
            & summary.metric.eq("Mean")
        ][["state", "correct", "low", "high", "lung", "lung_low", "lung_high"]]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("h", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
