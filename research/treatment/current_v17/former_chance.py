"""Can a shuffled diagnosis or another training split explain the follow-up result?"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import former_data as fd
import former_forecast as fc
import former_labels as fl
import former_later as later
from control_v21 import read
from reconstruct import coefficient

NAME = fd.MODEL
ALL = (NAME, *fd.BASES)
TOL = 1e-10


def weights(y):
    y = np.asarray(y, float)
    if (
        y.ndim != 2
        or not np.isin(y, [0, 1]).all()
        or (y.min(1) == 1).any()
        or (y.max(1) == 0).any()
    ):
        raise ValueError("Both diagnoses required")
    n = y.sum(axis=1, keepdims=True)
    return y / n - (1 - y) / (y.shape[1] - n)


def check_explicit(v, beta, center, target):
    expected = fd.ad.unit(v @ beta)
    pred = expected @ center.T
    np.testing.assert_allclose(
        pred,
        target / np.linalg.norm((v @ beta) - (v @ beta).mean()),
        atol=1e-11,
        rtol=1e-10,
    )


def standardized(y):
    a = np.asarray(y, float)
    return (a - a.mean(axis=-1, keepdims=True)) / a.std(axis=-1, keepdims=True)


def scores(t, genes, ranks, generated):
    labels, sel = fl.assignments(t)
    ix = pd.Index(t["genes"]).get_indexer(genes)
    if ix.min() < 0 or len(set(ix)) != len(ix):
        raise ValueError("Panel mismatch")
    if fd.sources(fd.EXTERNAL, fd.FORMER) != [fl.GROUP]:
        raise ValueError("Unexpected studies")
    center = ranks - ranks.mean(axis=1, keepdims=True)
    raw = t["data"][:, ix]
    complete = weights(labels) @ (raw @ center.T)
    base = {k: np.zeros_like(complete) for k in fd.BASES[:2]}
    base[fd.BASES[2]] = complete
    other = {k: np.zeros((fl.REPEATS, len(ranks))) for k in fd.BASES[:2]}
    other[fd.BASES[2]] = np.repeat(complete[sel[:1]], fl.REPEATS, axis=0)
    column = fd.BASES
    alt = generated is not None
    if alt:
        base[NAME] = np.zeros((len(sel), len(ranks)))
        other[NAME] = np.zeros((fl.REPEATS, len(ranks)))
    for draw, f, train, x, unique, _ in fl.scopes(t):
        sp = unique[0]
        z = sp.coord[sp.train].astype(float)
        beta = coefficient(z, x[sp.train])[:, ix]
        small = beta @ center.T
        np.testing.assert_array_equal(raw[train], x[sp.train][:, ix])
        target = base if draw == 0 else other
        take = slice(None) if draw == 0 else slice(draw - 1, draw)
        lab = labels if draw == 0 else labels[sel[:1]]
        w = weights(lab[:, train])
        direct = w @ (raw[train] @ center.T)
        reduced = w @ z
        projected = reduced @ small
        target[column[0]][take] += direct / fl.K
        target[column[1]][take] += projected / fl.K
        for k in sel[:4] if draw == 0 else [0]:
            np.testing.assert_allclose(
                (w[k] @ raw[train]) @ center.T, direct[k], atol=1e-10
            )
            check_explicit(reduced[k], beta, center, projected[k])
        if alt:
            states = generated[0][:, f] if draw == 0 else generated[1][take, f]
            avg = states.mean(axis=1)
            learned = avg @ small
            target[NAME][take] += learned / fl.K
            for k in range(min(4, len(avg))):
                if np.isfinite(avg[k]).all():
                    check_explicit(avg[k], beta, center, learned[k])
    return base, other, sel


def errors(x, y, test):
    """Ordinary least squares deletion identity with a different extra column per row."""
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Incomplete clinical rows")
    design = fc.scale(x, np.arange(len(y)))
    p = design @ np.linalg.pinv(design)
    residual = y - p @ y
    base = fc.leaveout(x) @ y - y
    np.testing.assert_allclose(-residual / (1 - np.diag(p)), base, atol=1e-9)
    q = test - test @ p.T
    scale = np.linalg.norm(q, axis=1, keepdims=True)
    if np.any(scale < 1e-12):
        raise ValueError("Degenerate score")
    q = q / scale
    err = -(residual - (q @ residual)[:, None] * q) / (1 - np.diag(p) - q * q)
    for i in range(min(3, len(test))):
        if np.isfinite(test[i]).all():
            explicit = fc.leaveout(np.column_stack([x, test[i]])) @ y
            np.testing.assert_allclose(err[i], explicit - y, atol=1e-8, rtol=1e-9)
    mse = (err**2).mean(1)
    mae = abs(err).mean(1)
    return {
        "mse": mse,
        "mae": mae,
        "gain": 1 - mse / (base**2).mean(),
        "absolute_gain": abs(base).mean() - mae,
    }


def inputs(folder, src, disarm, generated):
    t = fl.load(folder)
    if generated:
        measurements, evidence = fl.verify(t)
    else:
        measurements, evidence = None, {}
    _, c, y, axes, _, ranked, risk = later.inputs(src, disarm)
    genes = fd.frozen(src, disarm)[0]
    keep = later.groups(c)[later.FIRST]
    x = c[fc.BASIC].to_numpy(float)[keep]
    y = y[keep]
    base, other, sel = scores(t, genes, ranked[keep], measurements)
    ref = read(fd.OUT / "forecasts.csv").set_index("method")
    for name, arr in base.items():
        code = (fd.FORMER, name, "all")
        expected = risk[keep, list(axes).index(code)]
        value = arr[0 if name == NAME else sel[0]]
        np.testing.assert_allclose(
            standardized(value), standardized(expected), atol=1e-9
        )
    primary = {k: errors(x, y, v) for k, v in base.items()}
    new = {k: errors(x, y, v) for k, v in other.items()}
    for k, t in primary.items():
        name = fc.PLUS if k == NAME else f"{fd.FORMER}+{k}+all"
        for field, v in t.items():
            np.testing.assert_allclose(
                v[0 if k == NAME else sel[0]], ref.loc[name, field], atol=1e-8
            )
    return primary, new, sel, evidence


def row(label, name, test, all_values, at):
    ok = np.isfinite(all_values)
    observed = all_values[at]
    if not np.isfinite(observed):
        raise ValueError("Missing observed assignment")
    n = len(all_values)
    rank = np.sum(~ok | (all_values >= observed - TOL))
    q = np.nanquantile(all_values, [0.025, 0.50, 0.95, 0.975])
    return {
        "comparison": label,
        "method": name,
        "test": test,
        "observed": observed,
        "n": n,
        "at_least": rank,
        "fraction": rank / n,
        "missing": n - int(ok.sum()),
        "lower": q[0],
        "median": q[1],
        "q95": q[2],
        "upper": q[3],
    }


def summarize(primary, new, sel, info):
    rows = []
    records = []
    for field in ("gain", "absolute_gain"):
        for name in fd.BASES:
            arr = primary[name][field]
            rows.append(row("all", name, field, arr, sel[0]))
            rows.append(row("sample", name, field, arr[sel], 0))
        if NAME not in primary:
            continue
        strongest = np.stack([primary[k][field][sel] for k in fd.BASES]).max(0)
        score = primary[NAME][field]
        rows.append(row("sample", NAME, field, score, 0))
        rows.append(row("sample", NAME, "extra_" + field, score - strongest, 0))
    if NAME not in primary:
        return pd.DataFrame(rows), None, None, None
    for group, values, sub in [("assignment", primary, True), ("split", new, False)]:
        for k, stats in values.items():
            select = sel if sub and k != NAME else slice(None)
            for i, vals in enumerate(
                zip(*(v[select] for v in stats.values()), strict=True)
            ):
                records.append(
                    {
                        "group": group,
                        "index": i if sub else i + 1,
                        "method": k,
                        **dict(zip(stats, vals, strict=True)),
                    }
                )
    all_records = pd.DataFrame(records)
    subsets = []
    for draw in range(fl.REPEATS):
        record = {"split": draw + 1}
        for metric in ("mse", "mae"):
            others = {k: new[k][metric][draw] for k in fd.BASES}
            best = min(others, key=others.get)
            actual = new[NAME][metric][draw]
            record.update(
                {
                    metric: actual,
                    "best_" + metric: best,
                    "other_" + metric: others[best],
                    "beats_" + metric: actual < others[best] - TOL,
                }
            )
        record["beats_clinical"] = new[NAME]["gain"][draw] > TOL
        record["beats_all"] = record["beats_mse"] and record["beats_mae"]
        subsets.append(record)
    repeat = pd.DataFrame(subsets)
    table = pd.DataFrame(rows)
    v = table[table.method.eq(NAME)].set_index("test")
    retained = v.loc["gain", "fraction"] <= 0.05 and repeat.beats_clinical.sum() >= 10
    extra = (
        retained
        and v.loc["extra_gain", "fraction"] <= 0.05
        and repeat.beats_all.sum() >= 10
        and info["models"] == info["completed"]
    )
    gate = pd.DataFrame(
        [
            {
                "lead": retained,
                "prefer_model": extra,
                "overall_fraction": v.loc["gain", "fraction"],
                "extra_fraction": v.loc["extra_gain", "fraction"],
                "clinical_wins": repeat.beats_clinical.sum(),
                "both_wins": repeat.beats_all.sum(),
                "splits": len(repeat),
                "completed": info["completed"],
                "attempts": info["models"],
            }
        ]
    )
    return table, all_records, repeat, gate


def run(folder, src, disarm, check, measured_only=False):
    primary, new, sel, info = inputs(folder, src, disarm, not measured_only)
    table, records, repeat, gate = summarize(primary, new, sel, info)
    if measured_only:
        print(
            table[table.comparison == "all"][["method", "test", "fraction"]].to_string(
                index=False
            )
        )
        return
    for name, t in [
        ("labels", table),
        ("experiments", records),
        ("splits", repeat),
        ("label_decision", gate),
    ]:
        fd.save(name, t, check)
    print(gate.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("source", type=Path)
    p.add_argument("disarm", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--measured-only", action="store_true")
    args = p.parse_args()
    run(args.folder, args.source, args.disarm, args.check, args.measured_only)
