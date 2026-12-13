"""Select a setting outside the families that supplied training examples. Freeze before scoring."""

import argparse

import numpy as np
import pandas as pd

# isort: off
from membership import TASKS, directory, panel, round_dir, save
from fitness import MODES, W, compare, held, initial, ridge, sources
from feedback_train import archive
from controller import retrieve
from choose_policy import winner_data
from controllers import PRIMARY
from forecast import TITLE
from propose import DIM, DRAW, SEEDS, gaussian

EARLY = "Initial measurement"
LINK = "Fixed linked"
PREV = "RNA preferences"
PRIMARY_NAME = "ParticleGAN"
NOSTATE = "Refit without generated profiles"
NOEARLY = "Refit without initial measurement"
METHODS = {"full": PRIMARY_NAME, "no_state": NOSTATE, "no_early": NOEARLY}
ELITE = "Elite mean"
BEST = "Initial draws"
FRESH = "Fresh uniform"
NORMAL = "Gaussian"
RIDGE = "Supervised ridge"
CONTROL = "ParticleGAN controller settings"
END = {
    "copd": "Four-day airway growth Z > 1.96 at 5 µM.",
    "osteo": "Day 14 ALP/DNA at least control and MTS at least 80% at both times.",
    "alz": "Six neuron and glial thresholds in at least two of three later runs.",
}


def tag(name, seed):
    return name if seed == SEEDS[0] else name + f" ({seed})"


def describe(pools, role):
    return [
        {
            "stage": role,
            "study": p.study,
            "n": len(p.ids),
            "hit": int((p.y > 0).sum()),
            "warning": int((p.y < 0).sum()),
        }
        for p in pools
    ]


def run(d, mode, seed):
    a = sources(d, mode)
    orig, idx, first, diversity, rng = initial(a["initial"], seed)
    elites = orig[idx]
    generated = archive(d, mode, seed, elites)
    choices = {}
    stats = []
    records = []

    def detail(method, stage, x, scores, keep, count):
        if len(x) != len(scores) or not np.isfinite(x).all():
            raise ValueError("Missing settings")
        for j, (w, result) in enumerate(zip(x, scores, strict=True)):
            records.append(
                dict(
                    seed=seed,
                    mode=mode,
                    stage=stage,
                    method=method,
                    index=j,
                    retained=j in keep,
                    **result,
                    **dict(zip(W, w, strict=True)),
                )
            )
        stats.append(
            {
                "seed": seed,
                "mode": mode,
                "stage": stage,
                "method": method,
                "draws": len(x),
                "unique_weights": len(np.unique(x, axis=0)),
                "unique_sets": count,
                "mean_sd": x.std(0).mean(),
                "mean_signed": np.mean([r["net"] for r in scores]),
                "best_signed": max(r["net"] for r in scores),
            }
        )

    detail(BEST, "initial", orig, first, idx, diversity)
    candidates = {
        METHODS[mode]: generated,
        ELITE: elites.mean(0)[None, :],
        BEST: elites,
        FRESH: rng.uniform(-1, 1, (DRAW, DIM)),
        NORMAL: gaussian(elites, seed),
        RIDGE: ridge(a["initial"])[None, :],
    }
    if mode == "full":
        candidates[CONTROL] = retrieve(d, seed, elites)
    for method, weights in candidates.items():
        if weights is None:
            stats.append(
                {
                    "seed": seed,
                    "mode": mode,
                    "stage": "selection",
                    "method": method,
                    "draws": 0,
                    "unique_weights": 0,
                    "unique_sets": 0,
                }
            )
            continue
        scores, order, count = compare(a["selection"], weights)
        winner = order[0]
        detail(method, "selection", weights, scores, [winner], count)
        if mode == "full" or method == METHODS[mode]:
            choices[tag(method, seed)] = weights[winner]
    return choices, stats, records


def freeze(d, write=False):
    cases = panel(d)
    lab = cases[cases.role == "target"]
    picks = {}
    policy = []
    log = []
    stats = []
    info = []

    def add(method, w, p, variant):
        if p.y is not None or method in picks:
            raise ValueError("No outcome at selection")
        ix = p.order(w)
        picks[method] = p.ids[ix].tolist()
        policy.append(dict(method=method, mode=variant, **dict(zip(W, w, strict=True))))

    target = held(d)
    add(EARLY, np.eye(DIM)[14], target, "full")
    # Rank by raw measurements to check monotone scaling even at ties.
    exact = (
        lab.sort_values(["initial_value", "inchi"], ascending=[False, True])
        .id.iloc[:5]
        .tolist()
    )
    if picks[EARLY] != exact:
        raise ValueError("Saturation changed baseline order")
    add(LINK, np.eye(DIM)[10], target, "full")
    for seed in SEEDS:
        w = winner_data(d, seed)[0][PRIMARY]
        add(tag(PREV, seed), w, held(d, legacy=True), "legacy")
        for mode in MODES:
            result, dispersion, archive_rows = run(d, mode, seed)
            pools = held(d, mode)
            for name, weights in result.items():
                add(name, weights, pools, mode)
            stats.extend(dispersion)
            log.extend(archive_rows)
    if any(len(set(lst)) != 5 or not set(lst) <= set(lab.id) for lst in picks.values()):
        raise ValueError("Invalid target list")
    for role, pools in sources(d, "full").items():
        info.extend(describe(pools, role))
    root = directory(d)
    save(root / "sources.csv", pd.DataFrame(info), write)
    save(root / "dispersion.csv", pd.DataFrame(stats), write)
    save(root / "history.csv.gz", pd.DataFrame(log), write)
    save(root / "settings.csv", pd.DataFrame(policy), write)
    e = round_dir(d)
    save(
        e / "round.json",
        {
            "title": f"{TITLE[d]} · Follow-up after an initial assay",
            "endpoint": END[d],
            "design": f"Retrospective. Five of {len(lab)} parents in {lab.group.nunique()} families. Fit on two other assays without overlapping families. Known historical results. Numerical failures omitted and recorded.",
            "source": "research/treatment/feedback/PROTOCOL.md",
        },
        write,
    )
    save(e / "picks.json", picks, write)
    print(
        d,
        len(picks),
        "lists",
        len({tuple(sorted(v)) for v in picks.values()}),
        "distinct sets",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--target", choices=TASKS)
    a = parser.parse_args()
    for key in [a.target] if a.target else TASKS:
        freeze(key, a.write)
