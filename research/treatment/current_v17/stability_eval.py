"""Score locked trial estimates with each medicine carrying the same weight."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import molecule_eval as base
    import stability_predict as v
require_local(v, v.f, base)
a, s, f, P = v.a, v.s, v.f, v.P
SEEDS = f.SEEDS
UNITS = {
    **{str(i): (i,) for i in SEEDS},
    **{"pair" + str(i + 1): SEEDS[2 * i : 2 * i + 2] for i in range(4)},
    "first": SEEDS[:4],
    "second": SEEDS[4:],
    "combined": SEEDS,
}
REF = ("zero", "origin", "nearby", "penalized", "unpenalized")
COMP = (*REF, "clinical", "direct", "rotated", "center")
PERM = tuple("r" + str(i) for i in range(1, 14))
DETAILS = (*f.ARMS, *[k + "_neighbor" for k in f.ARMS], "center")
LOCK = P / "evaluation.json"
OUT = ("errors", "drugs", "scores", "contrasts", "omissions", "rotations", "transfer")
EPS = 1e-12


def truth(x, q):
    pd.testing.assert_frame_equal(v.queries(x), q, check_exact=True, check_dtype=False)
    state = json.loads((v.OUT / "evaluation.json").read_text())
    if state["outcomes"] != s.digest(v.OUT / "observations.csv") or state["tables"][
        "graded"
    ] != s.digest(v.OUT / "graded.csv"):
        raise ValueError("Outside evidence changed")
    l = a.read(v.OUT / "observations.csv").set_index("trial", verify_integrity=True)
    r = a.read(v.OUT / "graded.csv").set_index("trial", verify_integrity=True)
    e = q[q.panel != "main"]
    for item in e.itertuples():
        if (
            r.at[item.trial, "x"] != item.x
            or r.at[item.trial, "y"] != l.at[item.trial, "scaled"]
            or l.at[item.trial, "head_to_head"] != int(item.panel == "active")
        ):
            raise ValueError("Different comparison or visit")
    values = pd.concat(
        [x.set_index("trial", verify_integrity=True).y, l.loc[e.trial, "scaled"]],
        verify_integrity=True,
    )
    out = q[v.ID].copy()
    out["actual"] = out.trial.map(values)
    if not np.isfinite(out.actual).all() or len(out) != 44 or not out.trial.is_unique:
        raise ValueError("Outcome gap")
    return out


def panel(o, tables):
    runs = tables["runs"]
    if list(runs[["arm", "fold", "seed"]].itertuples(index=False, name=None)) != list(
        f.JOBS
    ):
        raise ValueError("Missing job")
    if not tables["controls"].trial.is_unique or set(tables["controls"].trial) != set(
        o.trial
    ):
        raise ValueError("Missing or repeated baseline row")
    g = tables["individual"]
    h = tables["swaps"]
    params = tables["coefficients"]
    expected = reports = swaps = 0
    for item in runs.itertuples():
        names = list(o.loc[o.fold == item.fold, "trial"])
        group = g[(g.arm == item.arm) & (g.fold == item.fold) & (g.seed == item.seed)]
        z = params[
            (params.arm == item.arm)
            & (params.fold == item.fold)
            & (params.seed == item.seed)
        ]
        steps = [k for k in f.STEPS if item.status == "ok" or k < int(item.failed)]
        if (
            len(steps) != item.saved
            or len(names) != item.queries
            or list(z.step) != steps
            or list(group.trial) != names * len(steps)
            or list(group.step) != list(np.repeat(steps, len(names)))
        ):
            raise ValueError("Changed checkpoint")
        expected += len(group)
        reports += len(z)
        if item.arm == "molecule":
            main = group[group.panel == "main"]
            r = h[(h.fold == item.fold) & (h.seed == item.seed)]
            if list(r.trial) != list(main.trial) or list(r.step) != list(main.step):
                raise ValueError("Changed rotation")
            swaps += len(r)
    if (
        (expected, reports, swaps) != (len(g), len(params), len(h))
        or not np.isfinite(g[["line", "neighbor", "center"]]).all().all()
        or not np.isfinite(h[list(PERM)]).all().all()
    ):
        raise ValueError("Extra or missing estimates")
    for df, cols in [(g, v.ID), (tables["controls"], v.ID), (h, v.m.ID)]:
        match = o.set_index("trial").loc[df.trial].reset_index()
        pd.testing.assert_frame_equal(
            match[cols],
            df[cols].reset_index(drop=True),
            check_exact=True,
            check_dtype=False,
        )


def blocks(mat):
    mat = mat.reindex(columns=SEEDS)
    if len(mat.columns) != 8 or mat.index.duplicated().any():
        raise ValueError("Wrong starts")
    for name, ids in UNITS.items():
        yield name, mat[list(ids)].mean(axis=1, skipna=False)


def individual(o, tables):
    g, h = tables["individual"], tables["swaps"]
    idx = o.trial

    def pack(method, unit, step, y):
        q = o[o.panel == "main"] if method in PERM else o
        a = q.copy()
        a["method"], a["unit"], a["step"] = method, unit, step
        a["estimate"] = a.trial.map(y)
        a["bias"] = a.estimate - a.actual
        a["error"] = abs(a.bias)
        a["correct"] = np.where(
            a.estimate.isna(), np.nan, np.sign(a.actual) == np.sign(a.estimate)
        )
        return a

    controls = tables["controls"].set_index("trial", verify_integrity=True).loc[idx]
    if not np.isfinite(controls[list(REF)]).all().all():
        raise ValueError("Missing control")
    for method in REF:
        yield pack(method, "combined", 0, controls[method])
    for step in f.STEPS:
        for arm in f.ARMS:
            sl = g[(g.arm == arm) & (g.step == step)]
            for col, method in [
                ("line", arm),
                ("neighbor", arm + "_neighbor"),
                ("center", "center"),
            ]:
                if col == "center" and arm != "molecule":
                    continue
                mat = sl.pivot(index="trial", columns="seed", values=col)
                for name, y in blocks(mat):
                    yield pack(method, name, step, y)
    for method in PERM:
        mat = (
            h[h.step == 3000]
            .pivot(index="trial", columns="seed", values=method)
            .reindex(columns=SEEDS)
        )
        yield pack(method, "combined", 3000, mat.mean(axis=1, skipna=False))


def summaries(e):
    cols = ["panel", "method", "unit", "step"]
    if e.duplicated(cols + ["trial"]).any():
        raise ValueError("Repeated error")
    d = (
        e.groupby([*cols, "drug", "family"], sort=False)
        .agg(
            n=("trial", "size"),
            scored=("estimate", "count"),
            mae=("error", "mean"),
            bias=("bias", "mean"),
            direction=("correct", "mean"),
        )
        .reset_index()
    )
    d.loc[d.n != d.scored, ["mae", "bias", "direction"]] = np.nan
    q = (
        d.groupby(cols, sort=False)
        .agg(
            drugs=("drug", "size"),
            complete=("mae", "count"),
            mae=("mae", "mean"),
            bias=("bias", "mean"),
            direction=("direction", "mean"),
        )
        .reset_index()
    )
    q.loc[q.drugs != q.complete, ["mae", "bias", "direction"]] = np.nan
    signs = e.assign(
        pos=e.actual > 0,
        neg=e.actual < 0,
        hit_positive=(e.actual > 0) & (e.estimate > 0),
        hit_negative=(e.actual < 0) & (e.estimate < 0),
    )
    counts = (
        signs.groupby(cols, sort=False)[["pos", "neg", "hit_positive", "hit_negative"]]
        .sum()
        .reset_index()
    )
    return d, q.merge(counts, on=cols, validate="one_to_one")


def gate(r):
    return bool(
        r["available"]
        and r["gain"] >= 10 - EPS
        and r["seeds"] >= 6
        and r["pairs"] >= 3
        and r["halves"] == 2
        and r["worst_omission"] < -EPS
        and r["upper"] < -EPS
    )


def contrasts(d):
    main = d[d.panel == "main"]
    order = main[["drug", "family"]].drop_duplicates().sort_values("drug")
    if len(order) != 14 or not order.drug.is_unique or order.family.nunique() != 6:
        raise ValueError("Missing drug family")
    labels, w, omit = base.resampling(order.family.to_numpy())
    core = main.loc[
        ((main.step == 3000) & ~main.method.isin(REF))
        | ((main.step == 0) & main.method.isin(REF))
    ]
    vals = {
        (k, u): v.set_index("drug", verify_integrity=True)
        .mae.loc[order.drug]
        .to_numpy()
        for (k, u), v in core.groupby(["method", "unit"])
    }

    def diff(control, unit):
        return (
            vals["molecule", unit]
            - vals[control, "combined" if control in REF else unit]
        )

    rows = []
    deltas = []
    perm = []
    for ctl in (*COMP, "molecule_neighbor", *PERM):
        gap = diff(ctl, "combined")
        avg = gap.mean()
        good = np.isfinite(gap).all()
        if ctl in PERM:
            perm.append(
                {
                    "method": ctl,
                    "mae": vals[ctl, "combined"].mean(),
                    "difference": avg,
                    "passed": bool(good and avg < -EPS),
                }
            )
            continue
        low, high = np.quantile(w @ gap, [0.025, 0.975])
        left = omit @ gap
        for key, value in zip(labels, left, strict=True):
            deltas.append({"control": ctl, "removed": key, "difference": value})
        parts = [diff(ctl, name).mean() for name in UNITS if name != "combined"]
        comp = vals[ctl, "combined"].mean()
        good = bool(good and comp > EPS and np.isfinite(parts).all())
        row = {
            "control": ctl,
            "required": ctl in COMP,
            "available": good,
            "mae": vals["molecule", "combined"].mean(),
            "reference": comp,
            "difference": avg,
            "gain": -100 * avg / comp if good else np.nan,
            "better_drugs": int((gap < -EPS).sum()),
            "lower": low,
            "upper": high,
            "seeds": sum(int(k < -EPS) for k in parts[:8]),
            "pairs": sum(int(k < -EPS) for k in parts[8:12]),
            "halves": sum(int(k < -EPS) for k in parts[12:]),
            "worst_omission": left.max(),
        }
        row["passed"] = gate(row)
        rows.append(row)
    return pd.DataFrame(rows), pd.DataFrame(deltas), pd.DataFrame(perm)


def adjudicate(d, checks, perm, failures):
    z = d[
        (d.panel == "extra")
        & (d.unit == "combined")
        & (
            ((d.method == "origin") & (d.step == 0))
            | ((d.method == "molecule") & (d.step == 3000))
        )
    ]
    t = z.pivot(index="drug", columns="method", values="mae")
    if set(t.index) != {"indacaterol", "ensifentrine"} or set(t.columns) != {
        "molecule",
        "origin",
    }:
        raise ValueError("Missing outside controls")
    q = checks[checks.required]
    if (
        set(q.control) != set(COMP)
        or len(q) != 9
        or set(perm.method) != set(PERM)
        or len(perm) != 13
    ):
        raise ValueError("Missing decision checks")
    t["passed"] = t.molecule < t.origin - EPS
    return t.reset_index(), {
        "failed": int(failures),
        "comparisons": int(q.passed.sum()),
        "rotations": int(perm.passed.sum()),
        "extra": int(t.passed.sum()),
        "passed": bool(
            not failures and q.passed.all() and perm.passed.all() and t.passed.all()
        ),
    }


def grade(o, t):
    panel(o, t)
    e = pd.concat(individual(o, t), ignore_index=True)
    d, q = summaries(e)
    c, om, pm = contrasts(d)
    add, res = adjudicate(d, c, pm, (t["runs"].status != "ok").sum())
    return dict(zip(OUT, (e, d, q, c, om, pm, add), strict=True)), res


def run(check):
    x, _ = v.p.locked()
    t = v.frozen()
    o = truth(x, t["queries"])
    data, res = grade(o, t)
    for k, g in data.items():
        s.save(P / (k + ".csv"), g.fillna("").to_dict("records"), check)
    inputs = [Path(__file__), v.LOCK, Path(base.__file__), v.OUT / "evaluation.json"]
    s.store_json(
        LOCK,
        {
            "inputs": {str(k.relative_to(v.HERE)): s.digest(k) for k in inputs},
            "tables": {k: s.digest(P / (k + ".csv")) for k in OUT},
            "decision": res,
        },
        check,
    )
    print("Repeated COPD forecasts", res)
    return data, res


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
