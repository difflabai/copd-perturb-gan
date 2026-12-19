"""Diagnose whether taking minima before combining features matters."""

import argparse
import gzip
import json

import numpy as np
import pandas as pd

import matching_freeze as mf
import matching_search as ms
import proposal_fit as pf
import proposal_freeze as prev
import proposal_model as pm
from common import HERE, PINS, fingerprint, publish, same

PLAN = "00abaa0665c8d3c17d4e1a2bc17300a5606371ec"
OUT = HERE / "batches"
CONTROL = OUT / "control"
ORIGINAL = "original"
ALIGNED = "aligned"
FORMS = [ORIGINAL, ALIGNED]
SPLITS = [*ms.mp.STAGES, "evaluation"]
TYPES = ("known", "null")
DATA_SEED = 20261219
LAMBDA = 0.1


def truth():
    rng = np.random.default_rng(DATA_SEED)
    data = {k: {} for k in TYPES}
    for stage, n in zip(SPLITS, [1000, 1000, 1000, 5000], strict=True):
        x = rng.standard_normal((4, n, 16))
        al, ah, bl, bh = x @ pm.TRUTH
        order = np.sign(np.minimum(al, ah) - np.minimum(bl, bh))
        null = rng.permutation(np.repeat([-1.0, 1.0], n // 2))
        for tag, y in zip(TYPES, [order, null], strict=True):
            data[tag][stage] = (x, y, np.full(n, 1 / n), np.arange(2 * n).reshape(n, 2))
    return data


def margin(batch, v):
    a, b, c, d = batch[0] @ v
    return np.minimum(a, b) - np.minimum(c, d)


def objective(batch, w, v, gradient=False):
    x, y, _, _ = batch
    al, ah, bl, bh = x @ v
    error = np.minimum(al, ah) - np.minimum(bl, bh) - y
    loss = np.sum(w * error**2) + LAMBDA * (v @ v)
    if not np.isfinite(loss):
        raise ValueError("Non-finite objective")
    if not gradient:
        return loss
    u = w * error
    a, b = al <= ah, bl <= bh
    g = (u * a) @ x[0] + (u * ~a) @ x[1] - (u * b) @ x[2] - (u * ~b) @ x[3]
    return loss, 2 * (g + LAMBDA * v)


def descend(batch, w, start):
    v = start.copy()
    before = objective(batch, w, v)
    updates = 0
    for _ in range(40):
        now, g = objective(batch, w, v, True)
        for j in range(17):
            proposal = v - (0.25 / 2**j) * g
            loss = objective(batch, w, proposal)
            if loss < now:
                v = proposal
                updates += 1
                break
        else:
            break
        if now - loss < 1e-10:
            break
    after = objective(batch, w, v)
    if after > before:
        raise ValueError("Increased training objective")
    return v, {"before": before, "after": after, "updates": updates}


def norm(v):
    peak = np.max(np.abs(v))
    if not np.isfinite(peak) or peak <= 0:
        raise ValueError("No direction")
    return v / peak


def directions(batch, seed=None, aligned=True):
    x, y, w, families = batch
    al, ah, bl, bh = x
    diff = np.minimum(al, ah) - np.minimum(bl, bh)
    ids, ix = np.unique(families.ravel(), return_inverse=True)
    ix = ix.reshape(families.shape)
    if (
        np.any(ix[:, 0] == ix[:, 1])
        or not np.all(np.isin(y, [-1, 1]))
        or (w <= 0).any()
    ):
        raise ValueError("Invalid training comparison")
    multipliers = (
        np.ones((1, len(ids)))
        if seed is None
        else np.random.default_rng(seed + 100).exponential(size=(24, len(ids)))
    )
    values = {ORIGINAL: []}
    if aligned:
        values[ALIGNED] = []
    log = []
    for j, row in enumerate(multipliers):
        weight = w * np.prod(row[ix], axis=1)
        weight /= weight.sum()
        a = diff.T * weight
        start = np.linalg.solve(a @ diff + LAMBDA * np.eye(16), a @ y)
        values[ORIGINAL].append(norm(start))
        if aligned:
            v, r = descend(batch, weight, start)
            values[ALIGNED].append(norm(v))
            log.append(dict(seed=seed or 0, example=j, **r))
    inputs = {k: np.stack(v) for k, v in values.items()}
    same(inputs[ORIGINAL], ms.fitted(batch, seed))
    return inputs, log


def preferences(data, seed, form, d, examples, archive=None):
    if seed not in pm.SEEDS or form not in FORMS or d not in [*PINS, *TYPES]:
        raise ValueError("Unknown experiment")
    if d in PINS:
        order, train = ms.order(d, seed, examples)
    else:
        order, train = "original", examples
    info = {"order": order, "study": d, "form": form, "examples": pf.digest(train)}
    if archive is None:
        record = {**pm.train(train, seed, prev.LINEAR), **info}
    else:
        record = archive
    if any(record[k] != v for k, v in info.items()):
        raise ValueError("Wrong examples, study or order")
    steps = prev.verify_run(record, prev.LINEAR, seed, train)
    candidates = ms.controls(examples, steps[0], seed)
    if record["status"] == "completed":
        candidates[ms.GAN] = steps[pm.STEPS[-1]].clip(-1, 1)
    picked = {}
    log = []
    for method, v in candidates.items():
        best, audit = ms.choice(None, data, v)
        picked[method] = best
        log.append(dict(form=form, seed=seed, method=method, **audit))
    return record, picked, log


def generated(path):
    records = []
    digests = {}
    losses = []
    choices = []
    held = {}
    replay = {}
    if path is not None:
        with gzip.open(path, "rt") as f:
            raw = json.load(f)
        replay = {(r["study"], r["seed"], r["form"]): r for r in raw}
        if len(raw) != len(replay) or len(raw) != len(TYPES) * len(pm.SEEDS) * len(
            FORMS
        ):
            raise ValueError("One fit per arm")
    for tag, sets in truth().items():
        x = {k: sets[k] for k in ms.mp.STAGES}
        held[tag] = sets["evaluation"]
        digests[tag] = {k: [pf.digest(z) for z in batch] for k, batch in sets.items()}
        for seed in [None, *pm.SEEDS]:
            examples, logs = directions(x["examples"], seed)
            losses.extend(dict(study=tag, **r) for r in logs)
            for form, ex in examples.items():
                if seed is None:
                    choices.append(
                        dict(
                            study=tag,
                            form=form,
                            seed=0,
                            method=ms.DIRECT,
                            **{f"w{i}": v for i, v in enumerate(ex[0])},
                        )
                    )
                    continue
                past = None if path is None else replay[tag, seed, form]
                record, picked, _ = preferences(x, seed, form, tag, ex, past)
                records.append(record)
                for method, row in picked.items():
                    choices.append(
                        dict(
                            study=tag,
                            form=form,
                            seed=seed,
                            method=method,
                            **{f"w{i}": v for i, v in enumerate(row)},
                        )
                    )
    return records, pd.DataFrame(choices), pd.DataFrame(losses), digests, held


def run(check=False, refit=False):
    if refit and not check:
        raise ValueError("Refits can only verify original runs")
    path = CONTROL / mf.RECORD
    if path.exists() and not check:
        raise FileExistsError("Keep any failed runs")
    records, picks, losses, hashes, held = generated(
        path if check and not refit else None
    )
    publish(CONTROL / "choices.csv", picks, check)
    publish(CONTROL / "data.json", hashes, check)
    publish(CONTROL / "loss.csv", losses, check)
    mf.save_records(records, path, check)
    stats = []
    for row in picks.itertuples(index=False):
        tag = row.study
        v = np.asarray(row[4:])[None, :]
        rate = ms.accuracy(held[tag], v)[0]
        passed = rate >= 0.85 if tag == "known" else 0.46 <= rate <= 0.54
        stats.append(
            {
                "study": tag,
                "form": row.form,
                "seed": row.seed,
                "method": row.method,
                "accuracy": rate,
                "in_range": passed,
            }
        )
    result = pd.DataFrame(stats)
    primary = result[result.form.eq(ALIGNED) & result.method.isin([ms.GAN, ms.DIRECT])]
    verdict = (
        len(primary) == 2 * (len(pm.SEEDS) + 1)
        and primary.in_range.all()
        and losses.after.lt(losses.before).all()
    )
    publish(CONTROL / "results.csv", result, check)
    files = [
        CONTROL / p
        for p in ["choices.csv", "data.json", "loss.csv", "results.csv", mf.RECORD]
    ]
    files.extend(
        HERE / p
        for p in [
            "BATCH_PLAN.md",
            "batch_control.py",
            "matching_search.py",
            "proposal_model.py",
            "proposal_freeze.py",
            "matching_freeze.py",
            "proposal_fit.py",
        ]
    )
    publish(
        CONTROL / "lock.json",
        {
            "plan": PLAN,
            "passed": bool(verdict),
            "wheel": pm.WHEEL,
            "hashes": {str(p.relative_to(HERE)): fingerprint(p) for p in files},
        },
        check,
    )
    print(result[result.method.isin([ms.GAN, ms.DIRECT])].to_string(index=False))
    print("Controls passed", bool(verdict))
    return bool(verdict)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--refit", action="store_true")
    args = p.parse_args()
    run(args.check, args.refit)
