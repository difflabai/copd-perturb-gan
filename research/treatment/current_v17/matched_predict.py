"""Lock mean lab changes and out-of-sample performance without loading trial outcomes."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

import matched_fit as fit
from airway_direction import MAP, PG, RAW, unit
from matched_fit import OUT, a, d, save

SHORT = "24h only"
EARLY = "6h only"
GEN = [f"step_{s}" for s in a.STEPS[:-1]]
SEPARATE = [f"seed_{s}" for s in a.SEEDS]
CORE = [PG, RAW, MAP]
METHODS = [*CORE, *GEN, *SEPARATE]
LINCS = ("budesonide", "azithromycin", "fluticasone propionate", "salmeterol")
WIDE = a.ROOT / "wider_tests"


def supported(f):
    states = [fit.load(f.space, d.ARM, seed) for seed in a.SEEDS]
    v = {RAW: f.direct, MAP: f.projected}
    for k in a.STEPS:
        x = []
        for seed, s in zip(a.SEEDS, states, strict=True):
            q = s[f"support_{k}"].astype(float)
            if q.shape != (2, 64, 8):
                raise ValueError("Unexpected shape")
            diff = (q[1].mean(0) - q[0].mean(0)) @ f.loading
            if k == a.STEPS[-1]:
                v[f"seed_{seed}"] = diff
            x.append(diff)
        v[PG if k == a.STEPS[-1] else f"step_{k}"] = np.mean(x, axis=0)
    if set(v) != set(METHODS) or not np.isfinite(list(v.values())).all():
        raise ValueError("Missing laboratory result")
    return v


def score(x, y):
    if x.shape != y.shape or not np.isfinite([x, y]).all() or not y.any():
        raise ValueError("Invalid prediction")
    return {
        "cosine": float(unit(x) @ unit(y)) if x.any() else np.nan,
        "mse": float(np.mean((x - y) ** 2)),
        "norm": float(np.linalg.norm(x) / np.linalg.norm(y)),
        "direction": bool(unit(x) @ unit(y) > 0) if x.any() else False,
    }


def average(p, train, h=None):
    keep = np.isin(p.donor, train)
    if h is not None:
        keep &= p.time == h
    if not keep.any():
        raise ValueError("Missing time")
    return fit.weights(p.donor[keep]) @ p.delta()[keep]


def curve(p, held, time):
    # Repeated subsets never become extra validation subjects.
    train = np.unique(p.donor[p.donor != held])
    goal = p.delta()[(p.donor == held) & (p.time == time)]
    if len(goal) != 1:
        raise ValueError("Pair count")
    for size in range(1, len(train) + 1):
        checks = [
            score(average(p, subset), goal[0]) for subset in combinations(train, size)
        ]
        yield dict(
            study=p.name,
            omit=held,
            hours=time,
            training=size,
            subsets=len(checks),
            **pd.DataFrame(checks).mean().to_dict(),
        )


def holdout(p):
    rows = []
    learning = []
    forecasts = []
    for person in np.unique(p.donor):
        f = fit.build(p, person)
        pred = supported(f)
        np.testing.assert_allclose(
            pred[RAW], average(p, f.space.train), rtol=0, atol=1e-12
        )
        if p.name == d.AZM:
            pred[SHORT] = average(p, f.space.train, 24)
            pred[EARLY] = average(p, f.space.train, 6)
        forecasts.append(pd.DataFrame(pred, index=p.genes))
        for hours in p.time[p.donor == person]:
            learning.extend(curve(p, person, hours))
            target = p.delta()[(p.donor == person) & (p.time == hours)][0]
            for name, x in {**pred, "zero": np.zeros_like(target)}.items():
                rows.append(
                    dict(
                        study=p.name,
                        omit=person,
                        hours=hours,
                        training=len(f.space.train),
                        method=name,
                        genes=len(p.genes),
                        **score(x, target),
                    )
                )
    total = pd.DataFrame(
        np.mean([x.values for x in forecasts], axis=0),
        index=p.genes,
        columns=forecasts[0].columns,
    )
    np.testing.assert_allclose(
        total[RAW], average(p, np.unique(p.donor)), atol=1.0e-12, rtol=0
    )
    return total, rows, learning


def contrasts(data):
    c, b, f, bf = (data[k] for k in d.ARMS)
    return {
        d.BUD: b - c,
        d.ADD: bf - f,
        "formoterol": f - c,
        "combination": bf - c,
        "interaction": bf - f - b + c,
    }


def checks(folder, name, axis):
    x = d.load(folder, "hbe" if name == d.ADD else "azithromycin")
    if name == d.ADD:
        values = contrasts(
            {k: x.loc[[d.hbe_title(k, i) for i in range(1, 7)]].mean(0) for k in d.ARMS}
        )
        np.testing.assert_allclose(values[d.ADD], axis[RAW], atol=1.0e-12, rtol=0)
        for label, v in values.items():
            yield f"primary_{label}", v
        x = d.load(folder, "beas")
        for hour in [1, 2, 6, 18]:
            y = contrasts(
                {
                    k: x.loc[[d.beas_title(k, hour, i) for i in range(1, 5)]].mean(0)
                    for k in d.ARMS
                }
            )
            for label, v in y.items():
                yield f"beas_{hour}h_{label}", v
    elif name == d.AZM:
        x = d.load(folder, "va10")
        for day in (4, 10, 22):
            u = x.loc[x.index.str.endswith(f"_d{day}")]
            tx = u.index.str.startswith("Az")
            if tx.sum() != 3 or len(tx) != (5 if day == 22 else 6):
                raise ValueError("Missing VA10")
            yield f"va10_{day}d", u[tx].mean(0) - u[~tx].mean(0)
    else:
        raise ValueError(name)


def other():
    t = a.cd.read(WIDE / "compounds.csv")
    m = t[t.name.isin(LINCS)].set_index("name", verify_integrity=True).loc[list(LINCS)]
    amounts = a.cd.read(WIDE / "amounts.csv")
    u = (
        amounts[amounts.pool == "all"]
        .set_index("key", verify_integrity=True)
        .loc[m.key]
    )
    x = a.cd.read(WIDE / "vectors.csv.gz")
    h = (
        x[x.pool == "all"]
        .drop(columns=["pool"])
        .set_index("key", verify_integrity=True)
        .loc[m.key]
        .T.astype(float)
    )
    h.columns = m.index
    if h.shape != (978, 4) or not np.isfinite(h).all().all() or not h.index.is_unique:
        raise ValueError("LINCS coverage")
    return h, m[["key"]].join(u, on="key").reset_index()


def lock(check):
    items = [
        OUT / f
        for f in [
            "coverage.csv",
            "inputs.json",
            "models.json",
            "sources.json",
            "cultures.json",
            "lab.csv.gz",
            "controls.csv.gz",
            "lines.csv.gz",
            "amounts.csv",
            "held.csv",
            "learning.csv",
            "summary.csv",
            "decision.json",
        ]
    ]
    items.extend(WIDE / f for f in ("amounts.csv", "compounds.csv", "vectors.csv.gz"))
    items.extend([a.HERE / "matched_predict.py", a.HERE / "airway_direction.py"])
    save(
        "laboratory.json",
        {str(f.relative_to(a.ROOT)): a.cd.stamp(f) for f in items},
        check,
    )


def read(file):
    tab = pd.read_csv(
        OUT / file,
        index_col="gene",
        float_precision="round_trip",
        keep_default_na=False,
        na_values=[""],
    )
    if not tab.index.is_unique:
        raise ValueError(file)
    return tab


def run(folder, check):
    pairs = list(fit.pairs(folder))
    fit.lock(pairs)
    fore = {}
    lab = {}
    held = []
    learning = []
    for p in pairs:
        frame, results, training = holdout(p)
        fore[p.name] = frame
        held.extend(results)
        learning.extend(training)
        if p.name in (d.ADD, d.AZM):
            lab.update(dict(checks(folder, p.name, frame)))
    np.testing.assert_allclose(
        fore[d.BUD][RAW], lab["primary_bud"], rtol=0.0, atol=1.0e-12
    )
    directions = pd.concat(
        [x.add_prefix(f"{k}_") for k, x in fore.items()], axis=1
    ).sort_index()
    lines, amounts = other()
    h = pd.DataFrame(held)
    n = pd.DataFrame(learning)
    matched = h[h.method == RAW].merge(
        n, on=["study", "omit", "training", "hours"], validate="one_to_one"
    )
    if len(matched) != 19:
        raise ValueError("Donor coverage")
    np.testing.assert_allclose(matched.mse_x, matched.mse_y, rtol=0, atol=1e-12)
    r = (
        h.groupby(["study", "hours", "method"])
        .agg(
            donors=("omit", "size"),
            positive=("direction", "sum"),
            mse=("mse", "mean"),
            cosine=("cosine", "mean"),
            norm=("norm", "mean"),
        )
        .reset_index()
    )
    decision = {}
    for k in d.KEYS:
        sub = r[(r.study == k) & (r.hours == (24 if k == d.AZM else 6))].set_index(
            "method"
        )
        decision[k] = bool(sub.mse[PG] < min(sub.mse[RAW], sub.mse[MAP]))
    for f, v in [
        ("lab.csv.gz", directions),
        ("controls.csv.gz", pd.DataFrame(lab).sort_index()),
        ("lines.csv.gz", lines),
    ]:
        save(f, v.rename_axis("gene").reset_index(), check)
    for f, v in [
        ("amounts.csv", amounts),
        ("held.csv", h),
        ("learning.csv", n),
        ("summary.csv", r),
        ("decision.json", decision),
    ]:
        save(f, v, check)
    lock(check)
    print(
        len(directions.columns), "primary directions", len(held), "held rows", decision
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.folder, args.check)
