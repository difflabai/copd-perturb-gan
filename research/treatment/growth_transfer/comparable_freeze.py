"""Freeze all retest choices, including the cell-disjoint and exposure checks."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import comparable_cells as cells
import comparable_targets as targets
import comparable_data as data
import comparable_half as half
import comparable_inputs as inputs
import comparable_search as search
from comparable_data import (
    FIRST,
    SECOND,
    OTHER,
    GROUPS,
    HERE,
    KEY,
    OUT,
    save,
    read,
    stamp,
)
from locked import testid
from model import COMP, sample_weights
from decide import stack
from assess_transfer import RAW

SINGLE = "Best component"
STACK = "Stack"
WITHOUT = "Stack without generated"
EQUAL = "Uniform"
BASIC = [*COMP, SINGLE, EQUAL, WITHOUT, STACK]
HOLD = ["test", "key", "name", "family", "sites", "source", "prism_level", "level"]
BASE = [*HOLD, "median", "peak", "within", "id"]
MAIN = search.PG + " 1200"
SUFFIX = {22: "A", 251: "B"}
COST = 10
CHECKS = {FIRST: "other-labs", SECOND: "gdsc2", OTHER: "gdsc1"}
DIR = HERE.parents[1] / "rounds"
AV = "Both halves"
NAMES = {
    "earlier": "Original training",
    "distinct": "Separate lab coding",
    "matched": "More lab data",
    "disjoint": "Exclude shared scans",
    "A": "Held cell group A",
    "B": "Held cell group B",
    AV: "Average across cell groups",
}
FRAMES = (*inputs.PANELS, *cells.HALF, AV)
REVIEW = [
    *RAW,
    "Median",
    "Distribution",
    "Curve",
    "Trees",
    "CellGemma measured",
    "CellGemma generated",
    SINGLE,
    WITHOUT,
    STACK,
    EQUAL,
]


def title(form, seed, name=MAIN):
    return f"{form} {name} {seed}"


def candidates(form):
    return [title(form, s) for s in search.SEEDS]


def prefix(task):
    return f"{NAMES[task]} · "


def subdir(task):
    return half.location(task) if task in cells.HALF else Path(task)


def place(target, task=None):
    tag = CHECKS[target]
    suffix = "" if not task else "-cells-" + task.lower()
    return DIR / f"2026-12-19-recheck-{tag}{suffix}"


def authorized(t):
    a = t[HOLD].merge(
        read("prism_features.csv.gz")[["key", "prism_level", "median"]],
        on=["key", "prism_level"],
        how="left",
        validate="m:1",
    )
    a = a.merge(
        read("blood.csv")[["key", "peak"]], on="key", how="left", validate="m:1"
    )
    a["within"] = a[["level", "prism_level"]].max(axis=1).le(a.peak)
    a["id"] = [testid(v) for v in a.to_dict("records")]
    if not a.id.is_unique or a["median"].isna().any() or not a["median"].ge(80).all():
        raise ValueError("Ineligible score row")
    return a


def ranks(t, values, count=COST):
    # Sort ties once, then use stable order for each column. Select one question per parent.
    q = t.reset_index(drop=True)
    v = np.asarray(values, dtype=float).reshape(len(t), -1)
    if not np.isfinite(v).all():
        raise ValueError("Bad score")
    ix = q.sort_values(
        ["key", "prism_level", "level", "source"], kind="stable"
    ).index.to_numpy()
    names = q.key.to_numpy()
    out = []
    for col in v.T:
        order = ix[np.argsort(-col[ix], kind="stable")]
        _, first = np.unique(names[order], return_index=True)
        out.append(order[np.sort(first)[:count]])
    return np.stack(out)


def one(task, frac):
    training, t = half.source(task) if task in cells.HALF else inputs.source(task, frac)
    if task in cells.HALF:
        t = t.merge(cells.cases()[KEY], on=KEY, how="inner", validate="1:1")
    x = training[COMP].to_numpy()
    y = training.warning.to_numpy()
    w = sample_weights(training)
    fam = training.family.to_numpy()
    meta = authorized(t)
    a = t[COMP].to_numpy()
    if len(a) != len(meta) or not t.key.reset_index(drop=True).equals(meta.key):
        raise ValueError("Changed test order")
    info = []
    output = {}
    audits = []
    div = []

    def add(name, b, u, at=0):
        pred = np.clip(a @ u + b, 0, 1)
        score = float(np.average((np.clip(x @ u + b, 0, 1) - y) ** 2, weights=w))
        if name in output or not np.isfinite(pred).all():
            raise ValueError("Invalid prediction")
        info.append(
            {
                "method": name,
                "intercept": float(b),
                "loss": score,
                "selected": int(at),
                **dict(zip(COMP, u, strict=True)),
            }
        )
        output[name] = pred

    for name, u in zip(COMP, np.eye(16), strict=True):
        add(name, 0, u)
    winner = np.argmin([v["loss"] for v in info])
    add(SINGLE, 0, np.eye(16)[winner])
    add(EQUAL, 0, np.ones(16) / 16)
    add(WITHOUT, *stack(x, y, w, 14))
    add(STACK, *stack(x, y, w, 16))
    if task == "earlier":
        ref = read(f"predictions_{frac}.csv.gz")
        order = meta.loc[meta.test.ne(OTHER), HOLD].reset_index(drop=True)
        ref = order[KEY].merge(ref, on=KEY, how="left", validate="1:1")
        old = ref[HOLD]
        pd.testing.assert_frame_equal(
            meta.loc[meta.test.ne(OTHER), HOLD], old, check_exact=True
        )
        np.testing.assert_allclose(
            pd.DataFrame(output).iloc[: len(old)][BASIC], ref[BASIC], atol=1e-12, rtol=0
        )
        # Use archived rounded weights to carry historical v17 diagnostics to series 1 as well.
        previous = read(f"weights_{frac}.csv")
        for _, r in previous[~previous.method.isin(BASIC)].iterrows():
            name = "v17 " + r["method"]
            add(name, r.intercept, r[COMP].to_numpy(float))
            np.testing.assert_allclose(
                output[name][: len(old)], ref[r["method"]], rtol=0, atol=1e-12
            )
            output[name][: len(old)] = ref[r["method"]]
    for form in search.FORMS:
        for seed in search.SEEDS:
            f = search.archive(subdir(task), frac, form, seed)
            data_run = search.load(f)
            steps = {s["step"]: s for s in data_run["steps"]}
            audits.append(
                {
                    "form": form,
                    "seed": seed,
                    "status": data_run["status"],
                    "failed_at": data_run.get("failed_at"),
                    "steps": max(steps, default=-1),
                    "scale": data_run["scale"],
                    "examples": stamp(OUT / f),
                }
            )
            for k, i, offsets, u, loss in search.summarize(
                x, y, w, fam, data_run, form, seed
            ):
                name = title(form, seed, k)
                add(name, offsets[i], u[i], i)
                if abs(loss[i] - info[-1]["loss"]) > 1e-12:
                    raise ValueError("Different development error")
                if k == search.MASK and np.any(u[i, 14:]):
                    raise ValueError("Mask failed")
                if k.startswith("ParticleGAN") or k in search.OTHERS:
                    v = np.clip(a @ u.T + offsets, 0, 1)
                    for lab, sub in meta.groupby("test"):
                        lists = ranks(sub, v[sub.index])
                        step = (
                            int(k.split()[-1])
                            if k.startswith("ParticleGAN")
                            else (0 if k == "Untrained" else -1)
                        )
                        raw = steps.get(step, {})
                        div.append(
                            {
                                "method": name,
                                "test": lab,
                                "proposals": len(lists),
                                "ordered": len(set(map(tuple, lists))),
                                "drug_lists": len(
                                    {
                                        tuple(sorted(sub.key.to_numpy()[r]))
                                        for r in lists
                                    }
                                ),
                                "unique_vectors": len(np.unique(u, axis=0)),
                                "spread": float(u.std(0).mean()),
                                "clipped": raw.get("outside"),
                                "raw_spread": raw.get("raw_spread"),
                            }
                        )
    output[RAW[0]] = meta.level.to_numpy()
    output[RAW[1]] = -meta["median"].to_numpy()
    result = pd.concat([meta, pd.DataFrame(output)], axis=1)
    return result, pd.DataFrame(info), pd.DataFrame(audits), pd.DataFrame(div)


def average(t, u):
    pd.testing.assert_frame_equal(t[BASE], u[BASE], check_exact=True)
    # Keep partial searches in separate files. Average only strategies present on both sides.
    t = t[[k for k in t if k in u]]
    methods = [k for k in t if k not in BASE]
    return pd.concat([t[BASE], (t[methods] + u[methods]) / 2], axis=1)


def lists(scores):
    items = []
    names = [k for k in scores if k not in BASE]
    for lab, q in scores.groupby("test"):
        for scope, z in (("all", q), ("within", q[q.within])):
            if z.key.nunique() < COST:
                raise ValueError("Under ten eligible drugs")
            orders = ranks(z, z[names].to_numpy())
            for method, ix in zip(names, orders, strict=True):
                picked = z.iloc[ix]
                if len(picked) != COST or not picked.key.is_unique:
                    raise ValueError("Invalid picks")
                items.append(
                    picked[BASE].assign(
                        scope=scope,
                        method=method,
                        score=picked[method],
                        rank=np.arange(1, COST + 1),
                    )
                )
    return pd.concat(items, ignore_index=True)


def metadata(test, task, n):
    desc = {
        FIRST: "NCI and CTRP",
        SECOND: "Sanger with solvent controls",
        OTHER: "Sanger with untreated controls",
    }
    extra = f" · held cell group {task}" if task else ""
    file = "CELL_SPLIT_PLAN" if task else "COMPARABLE_PLAN"
    return {
        "title": "Can we spot a growth warning in another test? " + desc[test] + extra,
        "endpoint": "A hit means growth below 80% of control on a second test. It flags an issue for review.",
        "design": f"Retrospective check on {n} compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit.",
        "source": f"research/treatment/growth_transfer/{file}.md",
    }


def rounds(all_picks, panels, check):
    files = []
    for lab in GROUPS:
        for test_half in [None] if lab == FIRST else [None, *cells.HALF]:
            t = panels[test_half or "earlier"]
            q = all_picks[(all_picks.test == lab) & (all_picks.scope == "all")]
            g = t[t.test.eq(lab)]
            root = place(lab, test_half)
            names = [
                *REVIEW,
                "v17 ParticleGAN repeat",
                "v17 Reordered diagnostic",
                *candidates("original"),
                *candidates("fitted"),
            ]
            slates = {}
            for arm in (
                ["earlier", "distinct", test_half] if test_half else list(inputs.PANELS)
            ):
                sub = q[q.panel.eq(arm) & q.layout.eq("split" if test_half else "full")]
                for k in names:
                    h = sub[sub.method.eq(k)].sort_values("rank")
                    if len(h):
                        slates[prefix(arm) + k] = h.id.tolist()
            if len(slates) < 3 or any(len(set(ls)) != COST for ls in slates.values()):
                raise ValueError("Invalid round")
            for f, v in [
                ("round.json", metadata(lab, test_half, g.key.nunique())),
                ("picks.json", slates),
            ]:
                file = root / f
                save(file, v, check)
                files.append(file)
    return files


def inventory():
    paths = [
        HERE / p
        for p in (
            "COMPARABLE_PLAN.md",
            "CELL_SPLIT_PLAN.md",
            "comparable_data.py",
            "comparable_inputs.py",
            "comparable_targets.py",
            "assemble.py",
            "sanger_layout.csv.gz",
            "comparable_search.py",
            "comparable_cells.py",
            "comparable_half.py",
            "comparable_freeze.py",
            "model.py",
            "decide.py",
            "sanger.py",
            "TRAINING.sha256",
            "blood.csv",
            "locked.py",
            "assess_transfer.py",
            "../measurement_plan/proposal_model.py",
            "../measurement_plan/expanded/support.csv",
            "../repurpose/release.py",
            "../formulation.source.json",
        )
    ]
    paths.extend(
        HERE / line.split()[1]
        for line in Path("TRAINING.sha256").read_text().splitlines()
    )
    for frac in inputs.FRACTIONS:
        paths.extend(
            HERE / f"{p}_{frac}.{ext}"
            for p, ext in [("predictions", "csv.gz"), ("weights", "csv")]
        )
    for arm in FRAMES:
        if arm == AV:
            continue
        p = OUT / subdir(arm)
        paths.extend(p.glob("inputs_*.csv.gz"))
        paths.extend(p.glob("proposals_*.json.gz"))
        paths.extend([p / "coverage.csv", p / "folds.csv"])
    for i in data.PHASE:
        paths.extend((OUT / f"series{i}").glob("*"))
    paths.extend((OUT / search.CONTROL).glob("*"))
    paths.extend(
        OUT / cells.DIR / f
        for f in ["training.csv", "design.csv", "lines.csv", "coverage.csv"]
    )
    paths.extend((OUT / "predictions").glob("*"))
    for k in data.GROUPS:
        for side in [None] if k == FIRST else [None, *cells.HALF]:
            paths.extend(place(k, side) / f for f in ["round.json", "picks.json"])
    return {
        "plan": data.PLAN,
        "split": "99b6daedb77940d6570201ac4938a3e3b5c20c9c",
        "version": search.pm.RELEASE,
        "sha256": {
            str(p.resolve().relative_to(HERE.parents[1])): stamp(p)
            for p in sorted(set(paths))
        },
    }


def frozen():
    data.verify_inputs()
    if inventory() != json.loads((OUT / "lock.json").read_text()):
        raise ValueError("Forecast or locked input changed")


def save_all(check):
    if not search.control(True, False):
        raise ValueError("Control failed")
    targets.locked()
    trained = {}
    details = [[], [], []]
    all_picks = []
    root = Path("predictions")
    for panel in FRAMES:
        for frac in inputs.sizes(panel) if panel in inputs.PANELS else [100]:
            if panel == AV:
                scores = average(trained["A"], trained["B"])
            else:
                scores, *rest = one(panel, frac)
                for records, frame in zip(details, rest, strict=True):
                    records.append(frame.assign(panel=panel, percent=frac))
            if frac == 100:
                trained[panel] = scores
                all_picks.append(
                    lists(scores).assign(
                        panel=panel,
                        layout="split" if panel in [*cells.HALF, AV] else "full",
                    )
                )
            save(root / f"{panel.replace(' ', '_')}_{frac}.csv.gz", scores, check)
            print(panel, frac, len(scores), len(scores.columns) - len(BASE), flush=True)
    for arm in ["earlier", "distinct"]:
        q = trained[arm]
        cropped = q[q.id.isin(trained[AV].id)].reset_index(drop=True)
        pd.testing.assert_frame_equal(
            cropped[BASE], trained[AV][BASE], check_exact=True
        )
        all_picks.append(lists(cropped).assign(panel=arm, layout="split"))
    picks = pd.concat(all_picks, ignore_index=True)
    rounds(picks, trained, check)
    save(root / "picks.csv.gz", picks, check)
    for k, logs in zip(["weights", "runs", "diversity"], details, strict=True):
        save(root / (k + ".csv"), pd.concat(logs, ignore_index=True), check)
    save("lock.json", inventory(), check)
    frozen()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    opt = p.parse_args()
    search.worked()
    save_all(opt.check)
