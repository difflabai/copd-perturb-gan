"""Score additional exact pairs using the original response-only transforms, with no target scores."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import (
    HERE,
    LABELS,
    MODELS,
    PINS,
    SEEDS,
    fingerprint,
    load,
    publish,
    same,
    scope,
    source,
)
from coverage_inputs import CELLS, FIXED, GROUP, OUT, PANEL, UNRESOLVED
from response import MAIN, SIDE, UNKNOWN, columns
from response_check import check_lock

ROUND = "2026-12-17-individual-limits"
OUTCOME = "expanded"
PENDING = "unresolved"
IDENT = ["key", "family", "low", "high", "n"]
TRIALS = 200
SEED = 20261217
RANGE = "c8d2f7aad4c01ac2d11fb4948219ad7f4c9d5919c7212c7102d0bab617dd0600"
SOURCES = ["first_direct", "later_direct", "first_separate", "later_separate"]


def project_sources(d, cache, check, *, out=OUT, expected=RANGE, paired=True):
    root, _ = source(d)
    import project_source as project

    jobs = load(out / "design.csv")
    jobs = jobs[jobs.disease.eq(d)]
    rows = load(out / "reference_samples.csv")
    full = rows[rows.disease.eq(d)]
    x = full.drop(columns="panel").drop_duplicates("sample_id").sort_values("sample_id")
    if (
        not x.sample_id.is_unique
        or set(x.line) & {CELLS[d]}
        or (d == "alz" and x.line.eq("NEU").any())
    ):
        raise ValueError("Reference samples")
    contrast = load(root / "repurpose/contrasts.csv.gz")
    with np.load(cache / "instances.npz", allow_pickle=False) as z:
        data = z["values"]
        if (
            hashlib.sha256(data.tobytes()).hexdigest() != expected
            or data.dtype != np.float32
            or not np.isfinite(data).all()
            or (data == -666).any()
        ):
            raise ValueError("Source matrix")
        np.testing.assert_array_equal(z["ids"], sorted(set(rows.sample_id)))
        np.testing.assert_array_equal(z["genes"], contrast.gene)
        idx = pd.Index(z["ids"]).get_indexer(x.sample_id)
        if idx.min() < 0:
            raise ValueError("Unknown reference")
        vals = data[idx].astype(float)
    wells, values = project.group(x, vals, project.PLATE + ["rna_well"])
    plates, v = project.group(wells, values, project.PLATE)
    plates = plates.join(
        x.groupby(project.PLATE).agg(
            detections=("sample_id", "size"),
            wells=("rna_well", "nunique"),
            project_code=("project_code", "first"),
        ),
        on=project.PLATE,
        validate="1:1",
    )
    plates["rank"] = plates.rna_plate.map(project.rank)
    if plates.detections.sum() != len(x) or plates.wells.sum() != len(wells):
        raise ValueError("Lost readings")
    for col in project.THRESHOLDS:
        plates[col] = project.project(v, contrast[col].to_numpy())
    publish(out / d / "plates.csv", plates, check)
    view = project.summarise(plates, v, contrast)
    ask = full[["panel", *GROUP]].drop_duplicates()
    y = ask.merge(view, on=GROUP, validate="m:1", how="left")
    if paired:
        y = y.merge(
            jobs[["panel", "key", "low", "high"]], on=["panel", "key"], validate="m:1"
        )
    else:
        if not full.sample_id.is_unique:
            raise ValueError("Duplicate reference")
        y = y.merge(jobs[["key", "pert_dose"]], on=["key", "pert_dose"], validate="m:1")
    if y.plates.isna().any() or len(y) != jobs.n.sum() * (2 if paired else 1):
        raise ValueError("Uncovered line")
    y = y.assign(scope="all", purpose="benchmark").sort_values(
        ["panel", "key", "line", "pert_dose"], ignore_index=True
    )
    publish(out / d / "lines.csv", y, check)


def params(d):
    folder = HERE / d / "response"
    check_lock(folder)
    w = load(folder / "weights.csv").set_index("model")
    r = load(folder / "ridge.csv").set_index("model")
    trans = load(folder / "transforms.csv").set_index("feature")
    names = w.columns.to_list()
    if (
        names != trans.index.to_list()
        or len(names) != 16
        or set(names[-2:]) != set(SIDE)
    ):
        raise ValueError("Input order")
    for seed in (22, 251):
        stamp = json.loads((folder / f"training_{seed}.json").read_text())
        if (stamp["seed"], stamp["recipe"], stamp["release"]) != (
            seed,
            "unified_v17",
            "0.18.1",
        ):
            raise ValueError("Frozen run")
    return names, w, r, trans


def estimates(x, weights):
    names, w, r, trans = weights
    if x.shape[-1] != 16 or not np.isfinite(x).all():
        raise ValueError("Features")
    z = (x - trans["mean"].to_numpy()) / trans.scale.to_numpy()
    scores = {name: x[..., names.index(name)] for name in ["Median", "Mean"]}
    for rule in SEEDS:
        scores[rule] = z @ w.loc[rule, names].to_numpy()
    for rule in ["Full ridge", "Direct ridge"]:
        scores[rule] = x @ r.loc[rule, names].to_numpy() + r.loc[rule, "intercept"]
    return np.stack([scores[r] for r in MODELS], axis=-1)


def collapse(a):
    # Last three axes are reference line, low/high, first/rest × direct/generated.
    if a.shape[-2:] != (2, 4):
        raise ValueError("Expected two levels and four responses")
    out = []
    for pair in [a[..., :2], a[..., 2:]]:
        p = pair.min(axis=-2)
        both = p.min(axis=-1)
        out.extend(
            [
                both.mean(axis=-1),
                np.median(both, axis=-1),
                both.max(axis=-1),
                both.min(axis=-1),
                p[..., 0].mean(axis=-1),
                p[..., 1].mean(axis=-1),
                (both > 0).mean(axis=-1),
            ]
        )
    out.extend(np.moveaxis(np.median(a[..., :2].min(axis=-1), axis=-2), -1, 0))
    return np.stack(out, axis=-1)


def subset(d):
    raw = load(scope(d) / "paired_levels/cap_lines.csv.gz")
    raw = raw[raw.scope.eq("all")].copy()
    old = load(HERE / d / "response/features.csv")
    ref = old[old.panel.eq(MAIN)].sort_values("key").reset_index(drop=True)
    if len(raw) != 2 * ref.n.sum() or raw.duplicated(GROUP).any():
        raise ValueError("Missing reference")
    weights = params(d)
    rng = np.random.default_rng(SEED)
    draws = {k: [] for k in [1, 2]}
    for (_, rows), (_, record) in zip(
        raw.groupby("key", sort=True), ref.iterrows(), strict=True
    ):
        t = rows.sort_values(["line", "pert_dose"])
        if (
            t.key.iloc[0] != record.key
            or not t.groupby("line").size().eq(2).all()
            or set(t.pert_dose) != {record.low, record.high}
        ):
            raise ValueError("Misaligned reference")
        u = t[SOURCES].to_numpy().reshape(int(record.n), 2, 4)
        same(collapse(u), record[weights[0]].to_numpy(dtype=float))
        ix = np.argsort(rng.random((TRIALS, len(u))), axis=1)
        for k, buffer in draws.items():
            x = collapse(u[ix[:, :k]])
            buffer.append(estimates(x, weights))
    return ref.key.to_list(), {k: np.stack(v, axis=1) for k, v in draws.items()}


def ranked(d, scores, check):
    allscores = []
    for tag, old, new in [
        (OUTCOME, MAIN, PANEL),
        (PENDING, UNKNOWN, UNRESOLVED),
        (FIXED, None, FIXED),
    ]:
        z = scores[scores.panel.eq(new)].copy()
        if not len(z):
            continue
        if old:
            prev = load(HERE / d / "response/predictions.csv.gz")
            prev = prev.loc[prev.panel.eq(old), IDENT + MODELS].copy()
            prev["panel"] = old
            z = pd.concat([prev, z], ignore_index=True)
        if z.key.duplicated().any():
            raise ValueError("Duplicate key")
        z.insert(0, "disease", d)
        z.insert(1, "comparison", tag)
        z = z.sort_values("key", ignore_index=True)
        for method in MODELS:
            z["Rank " + method] = (
                z[method].rank(method="first", ascending=False).astype(int)
            )
        allscores.append(z)
    final = pd.concat(allscores, ignore_index=True)
    publish(OUT / d / "ranks.csv", final, check)
    pick = []
    for tag, g in final.groupby("comparison"):
        for m in MODELS:
            p = g.sort_values("Rank " + m).head(10)
            pick.extend(
                {"comparison": tag, "model": m, "rank": i + 1, "key": k}
                for i, k in enumerate(p.key)
            )
    picks = pd.DataFrame(pick)
    publish(OUT / d / "choices.csv", picks, check)
    from fixed import emit

    folder = scope(d).parent / "rounds" / ROUND
    n = final.comparison.eq(OUTCOME).sum()
    if n != {"copd": 123, "osteo": 122, "alz": 10}[d]:
        raise ValueError("Size")
    chosen = picks[picks.comparison.eq(OUTCOME)]
    emit(folder / "PROTOCOL.md", (HERE / "COVERAGE_PLAN.md").read_text(), check)
    emit(
        folder / "picks.json",
        {m: t.key.tolist() for m, t in chosen.groupby("model")},
        check,
    )
    extra = (
        " Every method covers all ten medicines, so hit counts must tie."
        if n == 10
        else ""
    )
    emit(
        folder / "round.json",
        {
            "title": LABELS[d] + " · using each medicine’s blood estimate",
            "endpoint": f"Both the first plate and the remaining plates combined must clear the earlier direct gene threshold at both levels after 24 hours in {CELLS[d]}.",
            "design": f"Historical sensitivity check. Ten picks among {n} medicines. Kept the original pairs and used fewer reference cell lines only for new comparisons where needed.{extra} No treatment inference.",
            "source": f"research/rounds/{ROUND}/PROTOCOL.md",
        },
        check,
    )
    return final


def run(d, cache, check):
    _root, make = source(d)
    if cache:
        project_sources(d, cache, check)
    reference = load(OUT / d / "lines.csv")
    design = load(OUT / "design.csv")
    design = design[design.disease.eq(d)]
    weights = params(d)
    pieces = []
    for panel, lines in reference.groupby("panel"):
        k = ["key", "low", "high"]
        cov = make.measures(lines).merge(columns(lines), on=k, validate="1:1")
        z = design[design.panel.eq(panel)]
        if len(cov) != len(z):
            raise ValueError("Metadata coverage")
        cov = cov.merge(z[k + ["n", "family", "panel"]], on=k + ["n"], validate="1:1")
        pieces.append(cov)
    clean = pd.concat(pieces, ignore_index=True).sort_values(
        ["panel", "key"], ignore_index=True
    )
    publish(OUT / d / "features.csv", clean, check)
    out = clean[["panel", *IDENT]].copy()
    out[MODELS] = estimates(clean[weights[0]].to_numpy(), weights)
    # Replay every pre-existing score to confirm the model and column order.
    old = load(HERE / d / "response/features.csv")
    prev = load(HERE / d / "response/predictions.csv.gz")
    orig = prev[["panel", *IDENT]].merge(old, on=["panel", *IDENT], validate="1:1")
    if len(orig) != len(prev):
        raise ValueError("Missing old input")
    same(estimates(orig[weights[0]].to_numpy(), weights), prev[MODELS])
    result = ranked(d, out, check)
    keys, views = subset(d)
    stamps = {
        str(k): hashlib.sha256(z.round(10).tobytes()).hexdigest()
        for k, z in views.items()
    }
    publish(
        OUT / d / "draws.json",
        {"seed": SEED, "trials": TRIALS, "keys": keys, "rounded_10_places": stamps},
        check,
    )
    files = [
        "features.csv",
        "draws.json",
        "lines.csv",
        "plates.csv",
        "ranks.csv",
        "choices.csv",
    ]
    freeze = {file: fingerprint(OUT / d / file) for file in files}
    freeze.update(
        {
            file: fingerprint(OUT / file)
            for file in ["design.csv", "parents.csv", "reference_samples.csv"]
        }
    )
    publish(OUT / d / "lock.json", freeze, check)
    print(d, result.groupby("comparison").size().to_dict())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("disease", choices=PINS)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    run(args.disease, args.cache, args.check)
