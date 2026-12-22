"""Retain new model coefficients and predictions without the scored survey differences."""

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import stability_fit as f
require_local(f, f.p, f.m)
p, m, s, a, P, HERE = f.p, f.m, f.s, f.a, f.P, f.HERE
OUT = HERE / "outside"
Q = OUT / "query.csv"
LOCK = P / "predictions.json"
MODEL = P / "models"
EXTRA = {
    "NCT01119937": "glycopyrronium|tiotropium",
    "NCT01778062": "indacaterol",
    "NCT03443414": "ensifentrine",
    "NCT03937479": "ensifentrine",
}
FILES = ("queries", "controls", "runs", "coefficients", "individual", "swaps")
ID = [*m.ID, "panel", "against", "x"]


def queries(x):
    if (
        set(x.columns) != set(m.ID + ["x", "y", *m.INPUTS])
        or x.trial.duplicated().any()
        or len(x) != 40
    ):
        raise ValueError("Invalid training panel")
    roster = (
        x[["drug", "key", "family", "fold", *m.INPUTS]]
        .drop_duplicates()
        .set_index("drug", verify_integrity=True)
    )
    if len(roster) != 14 or not roster.key.is_unique:
        raise ValueError("Inconsistent identities")
    if json.loads((OUT / "inputs.json").read_text())["outside/query.csv"] != s.digest(
        Q
    ):
        raise ValueError("Changed airflow inputs")
    other = a.read(Q).set_index("trial", verify_integrity=True)
    if set(x.trial) & set(other.index) or set(other.columns) != {
        "key",
        "drug",
        "x",
        "scope",
    }:
        raise ValueError("Overlapping trials or unexpected columns")
    main = x.drop(columns="y").assign(panel="main", against="")
    add = []
    for trial, scope in EXTRA.items():
        row = other.loc[trial]
        if (
            row.scope != scope
            or row.drug != scope.replace("|", " vs ")
            or not np.isfinite(row.x)
        ):
            raise ValueError("Different comparison")
        left, *right = scope.split("|")
        v = roster.loc[left]
        if right and not all(
            v[k] == roster.loc[right[0], k] for k in ("family", "fold")
        ):
            raise ValueError("Comparator training family")
        add.append(
            dict(
                trial=trial,
                drug=left,
                **v.to_dict(),
                panel="active" if right else "extra",
                against=right[0] if right else "",
                x=row.x,
            )
        )
    return pd.concat([main, pd.DataFrame(add)], ignore_index=True)[ID + m.INPUTS]


def roster(q, column):
    g = (
        q.loc[q.panel == "main", ["key", "drug", column]]
        .drop_duplicates()
        .sort_values("key")
    )
    if len(g) != 14 or not g.key.is_unique or not g.drug.is_unique:
        raise ValueError("Repeated or absent medicine")
    return g


def vectors(o, q, b, column):
    if "y" in q or "y" in o:
        raise ValueError("Held labels unexpected")
    arr = [q.x.to_numpy(float)]
    if column is not None:
        d = roster(o, column).set_index("drug")[column]
        values = q.drug.map(d)
        if not q[column].equals(values):
            raise ValueError("Changed score")
        ref = q.against.map(d).where(q.panel == "active", float(b["center"]))
        arr.append((values - ref).to_numpy(float))
    t = np.column_stack(arr) / b["sd"][:-1]
    if not np.isfinite(t).all():
        raise ValueError("Nonfinite or unmatched query")
    np.testing.assert_array_equal(t[q.panel == "main"], b["query"])
    return t


def slope(z, w=None):
    z = np.asarray(z, dtype=float)
    if z.ndim != 2 or z.shape[1] not in (2, 3) or not np.isfinite(z).all():
        raise ValueError("Invalid joint matrix")
    if w is None:
        w = np.full(len(z), 1 / len(z))
    if len(w) != len(z) or np.any(w <= 0) or not np.isclose(w.sum(), 1):
        raise ValueError("Invalid weights")
    centered = z - (w @ z)
    r = centered * np.sqrt(w[:, None])
    v, _, rank, e = np.linalg.lstsq(r[:, :-1], r[:, -1], rcond=None)
    if rank != len(v) or e[-1] <= 0 or not np.isfinite(v).all():
        raise ValueError("Missing variation in design")
    return v, {
        "airflow": v[0],
        "score": v[1] if len(v) > 1 else "",
        "smallest": e[-1],
        "condition": e[0] / e[-1],
    }


def controls(x, o):
    entries = []
    for fold in range(4):
        q = o[o.fold == fold].reset_index(drop=True)
        records = q[ID].assign(zero=0.0)
        for arm in ("clinical", "molecule"):
            train, _, b = f.f.inputs(x, arm, fold)
            u = vectors(o, q, b, f.f.ARMS[arm][0])
            vals = p.estimate(dict(b, query=u), drugs=train.key.nunique())
            if arm == "clinical":
                records = records.assign(origin=vals.line, nearby=vals.pred)
            else:
                beta, _ = slope(b["z"], b["w"])
                records = records.assign(
                    penalized=vals.line, unpenalized=(u @ beta) * b["sd"][-1]
                )
        entries.append(records)
    v = pd.concat(entries, ignore_index=True)
    old = a.read(p.P / "baseline.csv")
    c = old[~old.half].set_index("trial", verify_integrity=True)
    on = v[v.panel == "main"]
    np.testing.assert_allclose(
        c.loc[on.trial, ["origin", "nearby", "line_generated"]],
        on[["origin", "nearby", "penalized"]],
        rtol=1e-12,
        atol=1e-12,
    )
    return v


def rotate(o, q, b):
    g = roster(o, "generated")
    if set(q.panel) != {"main"}:
        raise ValueError("Rotate the main drug panel only")
    out = []
    for shift in range(len(g)):
        y = dict(zip(g.key, np.roll(g.generated, shift), strict=True))
        out.append((q.key.map(y).to_numpy() - b["center"]) / b["sd"][1])
    x = np.column_stack(out)
    np.testing.assert_array_equal(x[:, 0], b["query"][:, 1])
    return x


def compute(x, o, root, job):
    arm, fold, seed = job
    info, b, held, g = f.replay(root, x, *job)
    q = o[o.fold == fold].reset_index(drop=True)
    main = q[q.panel == "main"]
    if list(main.trial) != list(held.trial) or set(q.trial) & set(info["training"]):
        raise ValueError("Unexpected overlap or order")
    u = vectors(o, q, b, f.f.ARMS[arm][0])
    tags = {"arm": arm, "fold": fold, "seed": seed}
    details = dict(
        **tags,
        drugs=info["drugs"],
        trials=len(info["training"]),
        queries=len(q),
        status=info["status"],
        failed=info["failed"],
        saved=len(g),
    )
    params = []
    rows = []
    swaps = []
    for step, z in g.items():
        v = p.estimate(dict(b, query=u), z)
        beta, report = slope(z)
        np.testing.assert_allclose(
            v.line, (u @ beta) * b["sd"][-1], rtol=1e-10, atol=1e-10
        )
        meta = {"arm": arm, "seed": seed, "step": step}
        params.append(dict(**tags, step=step, **report))
        lone = u[:, 0] * beta[0] * b["sd"][-1]
        state = q[ID].assign(
            **meta, line=v.line, neighbor=v.pred, center=lone, outside=v.outside
        )
        rows.extend(state.to_dict("records"))
        if arm == "molecule":
            changes = rotate(o, main, b)
            values = lone[main.index, None] + changes * beta[1] * b["sd"][-1]
            np.testing.assert_allclose(
                values[:, 0], state.loc[main.index, "line"], rtol=1e-10, atol=1e-10
            )
            swap = main[m.ID].assign(
                seed=seed, step=step, **{f"r{i}": values[:, i] for i in range(1, 14)}
            )
            swaps.extend(swap.to_dict("records"))
    return details, params, rows, swaps


def prior(x, ledger):
    for arm in f.ARMS:
        for fold in range(4):
            for seed in a.SEEDS:
                old = ledger[
                    (ledger.arm == arm) & (ledger.fold == fold) & (ledger.seed == seed)
                ]
                train, held, b = f.f.inputs(x, arm, fold)
                rec = p.receipt(p.MODEL, train, arm, fold, seed, b)
                if rec["status"] != "ok" or len(old) != len(held) * len(f.STEPS):
                    raise ValueError("Broken historical block")
                for r in rec["records"]:
                    z = p.replay(p.MODEL, arm, fold, seed, r, len(b["sd"]))
                    v = (
                        old[old.step == r["step"]]
                        .set_index("trial", verify_integrity=True)
                        .loc[held.trial]
                    )
                    beta, _ = slope(z)
                    np.testing.assert_allclose(
                        v.line,
                        (b["query"] @ beta) * b["sd"][-1],
                        rtol=1e-10,
                        atol=1e-10,
                    )
    print("Reproduced both archived starts, all folds and checkpoints", flush=True)


def proof():
    targets = {f.filename(*j) for j in f.JOBS}
    if {v.name for v in MODEL.iterdir()} != targets:
        raise ValueError("Missing archive or extra job")
    paths = (Path(__file__), Q, OUT / "inputs.json", f.PLAN, p.LOCK, *f.SOURCE)
    return {
        "source": {str(k.relative_to(HERE.parent)): s.digest(k) for k in paths},
        "states": {k: s.digest(MODEL / k) for k in sorted(targets)},
        "tables": {k: s.digest(P / (k + ".csv")) for k in FILES},
    }


def frozen():
    if json.loads(LOCK.read_text()) != proof():
        raise ValueError("Changed prediction inputs or results")
    return {k: a.read(P / (k + ".csv")) for k in FILES}


def run(x, external=None, inspect=None):
    o = queries(x)
    data = controls(x, o)
    prior(x, a.read(p.P / "individual.csv"))
    check = external is None
    root = MODEL if check else external
    if not check and root.resolve().is_relative_to(HERE.parents[2]):
        raise ValueError("Check archived fits without --root")
    if inspect is not None:
        for i in inspect:
            result = compute(x, o, root, f.JOBS[i])
            print(result[0], [len(v) for v in result[1:]])
        return
    if not check:
        MODEL.mkdir(exist_ok=True, parents=True)
    out = {k: [] for k in FILES}
    out["queries"] = o.to_dict("records")
    out["controls"] = data.to_dict("records")
    for n, job in enumerate(f.JOBS):
        result = compute(x, o, root, job)
        out["runs"].append(result[0])
        for key, v in zip(FILES[3:], result[1:], strict=True):
            out[key].extend(v)
        name = f.filename(*job)
        if not check:
            if (MODEL / name).exists() and s.digest(MODEL / name) != s.digest(
                root / name
            ):
                raise ValueError("Changed file on retry")
            if not (MODEL / name).exists():
                shutil.copyfile(root / name, MODEL / name)
        if not n % 16:
            print(n, job, flush=True)
    for k, v in out.items():
        s.save(P / (k + ".csv"), v, check)
    s.store_json(LOCK, proof(), check)
    print({k: len(v) for k, v in out.items()}, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--wheel", required=True, type=Path)
    cli.add_argument("--root", type=Path)
    cli.add_argument("--inspect", type=int, nargs="*")
    args = cli.parse_args()
    run(f.setup(args.wheel), args.root, args.inspect)
