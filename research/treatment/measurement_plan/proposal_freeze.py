"""Freeze final controller choices on development rows, then predict the blank tests."""

import argparse
import gzip
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import extend_rank
import family_fit
import head_rank
from common import HERE, PINS, fingerprint, load, publish, same
from gemma_features import COLS
from gemma_rank import KEYS
from proposal_fit import digest, folder, inputs, positive, scaled, screen
from proposal_model import (
    ARMS,
    RELEASE,
    ROOT,
    SEEDS,
    STEPS,
    TRIAL,
    WHEEL,
    examples,
    metrics,
    summarize,
)

REF = "v17-tanh"
LINEAR = "v21-linear"
CONTROLS = ["Starting examples", "Example mean", "Uniform", "Gaussian", "Untrained"]
MASK = {"projection", "example_projection"}
SUMMARY = ["positive", "diagnostics", "selected", "completion"]
# JSON objects have no order. Compute the same field order from original and archived draws.
MEASUREMENTS = (
    "latent_spread",
    "energy",
    "raw_spread",
    "outside",
    "spread",
    "example_spread",
    "center_error",
    "projection",
    "example_projection",
    "mean_energy",
)
LABELS = ["study", "split", "seed", "arm"]


def model(title, seed):
    return f"{title} {seed}"


def verify_run(run, arm, seed, train):
    if (run["seed"], run["arm"], run["config"], run["release"], run["wheel"]) != (
        seed,
        arm,
        list(TRIAL[arm]),
        RELEASE,
        WHEEL,
    ):
        raise ValueError("Changed model")
    completed = run["status"] == "completed"
    if completed and "failed_at" in run:
        raise ValueError("Success after failure")
    if not completed and (
        run["status"] not in ("LinAlgError", "nonfinite")
        or not 0 < run["failed_at"] <= STEPS[-1]
    ):
        raise ValueError("Unknown failure")
    expected = [s for s in STEPS if completed or s < run["failed_at"]]
    if not expected or [s["step"] for s in run["steps"]] != expected:
        raise ValueError("Missing checkpoint")
    raw = {}
    for step in run["steps"]:
        v = np.array(step["raw"])
        if (
            v.shape != train.shape
            or not np.isfinite(v).all()
            or not 0 <= step["latent_spread"] < np.inf
        ):
            raise ValueError("Invalid raw draws")
        for key, value in metrics(train, v).items():
            same(step[key], value)
        if arm.endswith("-tanh") and np.abs(v).max() > 1:
            raise ValueError("Invalid bounded layer")
        raw[step["step"]] = v
    return raw


def top(scores):
    return len(
        {
            tuple(sorted(ids))
            for ids in np.argsort(-scores, axis=0, kind="stable")[:10].T
        }
    )


def choose(x, w):
    if (
        len(w) not in (1, 24)
        or w.shape[1:] != (16,)
        or not np.isfinite(w).all()
        or np.abs(w).max() > 1
    ):
        raise ValueError("Unexpected budget")
    order, c, v, keys = screen(x, w, 3)
    ranked = order[:4]
    win, score, *_ = screen(x, w[ranked], 4)
    pick = int(ranked[win[0]])
    drugs = pd.DataFrame(v, index=keys).groupby(level=0, sort=True).min()
    return w[pick], {
        "vectors": len(w),
        "row_lists": top(v),
        "drug_lists": top(drugs.to_numpy()),
        "drugs": len(drugs),
        "rows": len(v),
        "best_fold3": float(c.max()),
        "average_fold3": float(c.mean()),
        "best_fold4": float(score.max()),
        "index": pick,
    }


def positive_table(records):
    result = []
    for r in records:
        a = examples(r["seed"])
        verify_run(r, r["arm"], r["seed"], a)
        for s in r["steps"]:
            result.append(
                dict(
                    arm=r["arm"],
                    seed=r["seed"],
                    rate=r["config"][-1],
                    status=r["status"],
                    step=s["step"],
                    **{k: s[k] for k in MEASUREMENTS},
                )
            )
    return pd.DataFrame(result)


def run_data(directory, d, split, seed, arm):
    f = directory / "fits" / f"{d}-{split}-{seed}-{arm}.json"
    return json.loads(f.read_text())


def single(directory, d, split, seed, arms, store):
    f = folder(d, split)
    x, ex, rows, name, saved = inputs(f, seed)
    w = load(f / "weights.csv").set_index("model")
    init = None
    choices = {}

    def record(arm, v, step, summary, eligible):
        if not eligible and step == 0:
            return
        best, work = choose(x, v)
        key = {"study": d, "split": split, "seed": seed, "arm": arm}
        store["diagnostics"].append(
            {
                **key,
                "step": step,
                **{
                    k: summary[k]
                    for k in MEASUREMENTS
                    if k not in MASK and k in summary
                },
                **work,
            }
        )
        if not eligible:
            return
        model_name = model(arm, seed)
        compare = model("ParticleGAN", seed) if arm == REF else model_name
        if arm in [REF, *CONTROLS[:-1]]:
            np.testing.assert_array_equal(w.loc[compare, COLS].to_numpy(), best)
        choices[model_name] = best
        store["selected"].append(
            {**key, "index": work["index"], **dict(zip(COLS, best, strict=True))}
        )

    for arm in arms:
        r = run_data(directory, d, split, seed, arm)
        if (r["study"], r["split"], r["order"], r["examples"]) != (
            d,
            split,
            name,
            digest(rows),
        ):
            raise ValueError("Unequal training inputs")
        raw = verify_run(r, arm, seed, rows)
        store["records"].append(r)
        store["completion"].append(
            {
                "study": d,
                "split": split,
                "seed": seed,
                "arm": arm,
                "order": name,
                "rate": TRIAL[arm][-1],
                "status": r["status"],
                "failed_at": r.get("failed_at"),
                "checkpoints": len(raw) - 1,
                "example_hash": digest(rows),
            }
        )
        if arm == LINEAR:
            init = raw[0]
        for step, summary in zip(raw, r["steps"], strict=True):
            if arm == REF and step:
                old = saved.loc[saved.source.eq(str(step)), COLS].to_numpy()
                np.testing.assert_array_equal(old, raw[step])
            record(
                arm,
                raw[step].clip(-1, 1),
                step,
                summary,
                step == STEPS[-1] and r["status"] == "completed",
            )
    if init is None:
        raise ValueError("Missing initialization")
    baseline = {
        label: saved.loc[saved.source.eq(source), COLS].to_numpy()
        for label, source in [
            ("Starting examples", "starting examples"),
            ("Uniform", "uniform"),
            ("Gaussian", "Gaussian"),
        ]
    }
    baseline.update({"Example mean": ex.mean(0, keepdims=True), "Untrained": init})
    for title, v in baseline.items():
        record(title, v.clip(-1, 1), 0, metrics(ex, v), True)
    return x, choices


def predict(directory, d, split, arms, store):
    f = folder(d, split)
    active = {}
    for seed in SEEDS:
        x, s = single(directory, d, split, seed, arms, store)
        active.update(s)
    _, mu, sd = scaled(x[COLS].to_numpy(), x.fold.ge(0).to_numpy())
    t = load(f / "transforms.csv").set_index("feature").loc[COLS]
    np.testing.assert_array_equal(mu, t["mean"].to_numpy())
    np.testing.assert_array_equal(sd, t.scale.to_numpy())
    names = list(active)

    def apply(t):
        z = (t[COLS].to_numpy() - mu) / sd
        out = t.assign(**{m: z @ w for m, w in active.items()})
        if not np.isfinite(out[names]).all().all():
            raise ValueError("Nonfinite predictions")
        return out

    if split == "full":
        h = head_rank.OUT / d
        design = load(h / "design.csv")
        levels = load(h / "levels.csv", usecols=[*head_rank.INDEX, *COLS])
        if set(x.loc[x.fold.ge(0), "key"]) & set(levels.key):
            raise ValueError("A reserved drug is in development")
        with patch.object(head_rank, "METHODS", names):
            scores = head_rank.collapse(head_rank.inputs(design), apply(levels))
            table = head_rank.difference(design, scores)
        # Save the open questions as well. Their missing answers stay missing.
        e = apply(x[x.fold.lt(0) & x.comparison.eq("unresolved")])
        if set(e.side) != {"low", "high"} or e.duplicated([*KEYS, "side"]).any():
            raise ValueError("Unpaired")
        dose = e.pivot(index=KEYS, columns="side", values="pert_dose")[["low", "high"]]
        if dose.isna().any().any():
            raise ValueError("Absent level")
        open_rows = dose.join(e.groupby(KEYS)[names].min()).reset_index()
        original = load(h / "predictions.csv")
        if not table[list(design)].equals(original[list(design)]):
            raise ValueError("Changed comparison")
    else:
        test = x[x.fold.lt(0)]
        with patch.object(family_fit, "MODELS", names):
            table = family_fit.paired(apply(test), int(split[-1]))
            old = load(f / "predictions.csv")
            if not old[family_fit.DIMS].equals(
                test[family_fit.DIMS].reset_index(drop=True)
            ):
                raise ValueError("Changed family panel")
        original = family_fit.paired(old, int(split[-1]))
        open_rows = None
    for seed in SEEDS:
        if model(REF, seed) in names:
            same(table[model(REF, seed)], original[model("ParticleGAN", seed)])
        for title in ("Gaussian", "Uniform"):
            same(table[model(title, seed)], original[model(title, seed)])
    return table, open_rows


def dump(path, records, check):
    data = gzip.compress(
        (
            json.dumps(records, separators=(",", ":"), allow_nan=False, sort_keys=True)
            + "\n"
        ).encode(),
        mtime=0,
    )
    if check:
        if gzip.decompress(path.read_bytes()) != gzip.decompress(data):
            raise ValueError("Draw archive changed")
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)


def freeze(
    directory, check=False, studies=tuple(PINS), splits=tuple(family_fit.SPLITS)
):
    controls = positive(directory / "positive")
    selected = summarize(controls)
    arms = [*ARMS] + ([selected] if selected else [])
    store = {"records": [], "completion": [], "diagnostics": [], "selected": []}
    store["positive"] = positive_table(controls)
    full = studies == tuple(PINS) and splits == tuple(family_fit.SPLITS)
    files = [
        HERE / n
        for n in (
            "PROPOSAL_PLAN.md",
            "proposal_fit.py",
            "proposal_model.py",
            "proposal_freeze.py",
        )
    ]

    def write(f, value):
        if not full:
            return
        publish(f, value, check)
        files.append(f)

    for d in studies:
        if family_fit.lock(d) != json.loads(
            (family_fit.OUT / d / "lock.json").read_text()
        ) or head_rank.lock(d) != json.loads(
            (head_rank.OUT / d / "lock.json").read_text()
        ):
            raise ValueError("Previous predictions changed")
        if extend_rank.hashes(d) != json.loads(
            (extend_rank.OUT / d / "lock.json").read_text()
        ):
            raise ValueError("Changed full training set")
        files.extend(
            [
                p / d / "lock.json"
                for p in (family_fit.OUT, head_rank.OUT, HERE / "extension")
            ]
        )
        table, pending = predict(directory, d, "full", arms, store)
        write(ROOT / d / "pairs.csv", table)
        write(ROOT / d / "questions.csv", pending)
        panels = []
        for j in splits:
            a, _ = predict(directory, d, f"fold_{j}", arms, store)
            panels.append(a)
        if panels:
            results = pd.concat(panels, ignore_index=True).sort_values(
                family_fit.IDENT, ignore_index=True
            )
            write(ROOT / d / "families.csv", results)
        print(d, len(table), len(pending), len(panels), flush=True)
    if full:
        for key in SUMMARY:
            write(ROOT / f"{key}.csv", pd.DataFrame(store[key]))
        archive = ROOT / "draws.json.gz"
        dump(archive, {"positive": controls, "fits": store["records"]}, check)
        files.extend(
            [
                archive,
                HERE.parent / "repurpose" / "release.py",
                HERE.parent / "formulation.source.json",
            ]
        )
        record = {
            "release": RELEASE,
            "wheel": WHEEL,
            "small": selected,
            "hashes": {str(p.relative_to(HERE.parent)): fingerprint(p) for p in files},
        }
        publish(ROOT / "lock.json", record, check)
    return store


def restore(directory):
    src = json.loads(gzip.decompress((ROOT / "draws.json.gz").read_bytes()))
    if set(src) != {"positive", "fits"} or any(directory.iterdir()):
        raise ValueError("Use a new temporary directory for both archives")
    for part in ("positive", "fits"):
        dest = directory / part
        dest.mkdir(parents=True, exist_ok=True)
        for entry in src[part]:
            if (
                entry["arm"] not in TRIAL
                or entry["seed"] not in SEEDS
                or (
                    part == "fits"
                    and (
                        entry["study"] not in PINS
                        or entry["split"]
                        not in ["full", *(f"fold_{i}" for i in family_fit.SPLITS)]
                    )
                )
            ):
                raise ValueError("Unknown run")
            target = dest / (
                f"{entry['arm']}-{entry['seed']}.json"
                if part == "positive"
                else f"{entry['study']}-{entry['split']}-{entry['seed']}-{entry['arm']}.json"
            )
            if target.parent != dest or target.exists():
                raise ValueError("Use empty temporary directory")
            target.write_text(json.dumps(entry, allow_nan=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.directory is None:
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder_name:
            path = Path(folder_name)
            restore(path)
            freeze(path, True)
    else:
        freeze(a.directory, a.check)
