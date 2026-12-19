"""Use the released generator on sixteen out-of-family predictions."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.special import softmax

import comparable_inputs as inputs
from comparable_data import HERE, OUT, save, stamp
from decide import stack
from model import COMP, sample_weights

sys.path.insert(0, str(HERE.parent / "measurement_plan"))
import proposal_model as pm

RECIPE = "v21-linear"
FORMS = ("original", "fitted")
SEEDS = inputs.SEEDS
ALL = pm.STEPS
CONTROL = "control"
ENDS = ("known", "shuffled")
PG = "ParticleGAN"
OTHERS = [
    "Starting examples",
    "Example mean",
    "Untrained",
    "Uniform draws",
    "Gaussian draws",
]
MASK = "Without generated"
BATCHES = (*OTHERS, *(PG + " " + str(i) for i in ALL if i > 0))


def worked():
    if os.environ.get("MKL_CBWR") != "COMPATIBLE" or pm.spec()["release"] != "0.19.0":
        raise ValueError("Different library environment")


def simulated():
    rng = np.random.default_rng(20261219)
    x = rng.uniform(0.2, 0.8, (3000, 16))
    y = x[:, :4].mean(axis=1)
    return (
        x[:1000],
        x[1000:],
        {
            "known": (y[:1000], y[1000:]),
            "shuffled": (rng.permutation(y[:1000]), rng.permutation(y[1000:])),
        },
    )


def design(panel, frac):
    train, t = inputs.source(panel, frac)
    return (
        train[COMP].to_numpy(),
        train.warning.to_numpy(),
        sample_weights(train),
        train.family.to_numpy(),
        t,
    )


def error(x, y, w, b, theta):
    pred = np.clip(x @ theta.T + b, 0, 1)
    return np.average((pred - y[:, None]) ** 2, weights=w, axis=0)


def training_examples(x, y, w, family, form, seed):
    rng = np.random.default_rng(seed)
    if form == "original":
        v = rng.uniform(-1, 1, (64, 16))
        loss = error(x, y, w, 0, softmax(4 * v, axis=1))
        return v[np.argsort(loss, kind="stable")[:24]], 1.0
    if form != "fitted":
        raise ValueError("Unknown example construction")
    fam, ix = np.unique(family, return_inverse=True)
    values = []
    for _ in range(24):
        mult = rng.exponential(size=len(fam))
        ww = w * mult[ix]
        ww = ww * (w.sum() / ww.sum())
        values.append(stack(x, y, ww, 16)[1])
    scale = max(1.0, float(np.max(np.abs(values))))
    return np.stack(values) / scale, scale


def mapping(x, y, w, form, scale, points, mask=False):
    if (
        points.shape[1] != 16
        or not np.isfinite(points).all()
        or (abs(points) > 1).any()
    ):
        raise ValueError("Outside the preference box")
    if form == "original":
        a = softmax(4 * points, axis=1)
        if mask:
            a[:, 14:] = 0
            a /= a.sum(axis=1, keepdims=True)
        b = np.zeros(len(a))
    elif form == "fitted":
        a = scale * points
        if mask:
            a[:, 14:] = 0
        b = np.average(y[:, None] - x @ a.T, weights=w, axis=0)
    else:
        raise ValueError("Unknown construction")
    return b, a


def trial(x, y, w, family, form, seed):
    worked()
    real, scale = training_examples(x, y, w, family, form, seed)
    record = pm.train(real, seed, RECIPE)
    record.update({"examples": real.tolist(), "scale": scale, "form": form})
    return record


def vectors(info):
    ex = np.array(info["examples"])
    seed = info["seed"]
    steps = {a["step"]: np.array(a["raw"]) for a in info["steps"]}
    if len(steps) != len(info["steps"]) or (
        info["status"] == "completed" and list(steps) != list(ALL)
    ):
        raise ValueError("Training did not run in order")
    vs = {OTHERS[0]: ex, OTHERS[1]: ex.mean(axis=0, keepdims=True)}
    if 0 in steps:
        vs[OTHERS[2]] = steps[0].clip(-1, 1)
    vs[OTHERS[3]] = np.random.default_rng(seed + 100).uniform(-1, 1, (24, 16))
    vs[OTHERS[4]] = (
        np.random.default_rng(seed + 200)
        .multivariate_normal(ex.mean(0), np.cov(ex, rowvar=False), size=24)
        .clip(-1, 1)
    )
    for step, pt in steps.items():
        if step:
            vs[f"{PG} {step}"] = pt.clip(-1, 1)
    return vs


def summarize(x, y, w, family, record, form, seed):
    if (
        record["arm"] != RECIPE
        or record["seed"] != seed
        or record["form"] != form
        or record["release"] != pm.RELEASE
        or record["wheel"] != pm.WHEEL
    ):
        raise ValueError("Unexpected run")
    examples, s = training_examples(x, y, w, family, form, seed)
    np.testing.assert_array_equal(examples, record["examples"])
    if s != record["scale"]:
        raise ValueError("Different scale")
    for name, v in vectors(record).items():
        b, coef = mapping(x, y, w, form, s, v)
        losses = error(x, y, w, b, coef)
        k = int(np.argmin(losses))
        yield name, k, b, coef, losses
        if name == f"{PG} 1200":
            b0, c0 = mapping(x, y, w, form, s, v[[k]], mask=True)
            yield MASK, 0, b0, c0, error(x, y, w, b0, c0)


def control(check, refit):
    worked()
    x, z, response = simulated()
    w = np.ones(len(x))
    fam = np.arange(len(x))
    meta = []
    for mode, (y, target) in response.items():
        baseline = np.mean((z.mean(1) - target) ** 2)
        direct = stack(x, y, w, 16)
        direct_error = np.mean((np.clip(z @ direct[1] + direct[0], 0, 1) - target) ** 2)
        for seed in SEEDS:
            f = Path(CONTROL) / f"{mode}_{seed}.json.gz"
            if check and not refit:
                info = load(f)
            else:
                info = trial(x, y, w, fam, "fitted", seed)
                save(f, info, check)
            row = {
                "task": mode,
                "seed": seed,
                "status": info["status"],
                "uniform_error": float(baseline),
                "direct_error": float(direct_error),
                "passed": False,
            }
            for k, i, beta, coef, loss in summarize(x, y, w, fam, info, "fitted", seed):
                if k != PG + " 1200":
                    continue
                pred = np.clip(z @ coef[i] + beta[i], 0, 1)
                err = np.mean((pred - target) ** 2)
                corr = np.corrcoef(pred, target)[0, 1] if np.ptp(pred) > 0 else 0.0
                row.update(
                    error=float(err),
                    correlation=float(corr),
                    passed=bool(err < baseline if mode == "known" else abs(corr) < 0.1),
                )
            meta.append(row)
    data = {
        "runs": meta,
        "ok": all(q["passed"] for q in meta),
        "implementation": stamp(Path(__file__)),
        "engine": stamp(pm.__file__),
    }
    save(Path(CONTROL) / "decision.json", data, check)
    print(json.dumps(data), flush=True)
    return data["ok"]


def load(name):
    import gzip

    return json.loads(gzip.decompress((OUT / name).read_bytes()))


def archive(panel, frac, form, seed):
    return Path(panel) / f"proposals_{frac}_{form}_{seed}.json.gz"


def jobs():
    if not (OUT / CONTROL / "decision.json").is_file():
        raise ValueError("Control must run first")
    ok = control(True, False)
    for panel in inputs.PANELS:
        for frac in inputs.sizes(panel):
            for form in FORMS if ok else FORMS[:1]:
                for seed in SEEDS:
                    yield panel, frac, form, seed


def run(job, check):
    panel, frac, form, seed = job
    x, y, w, fam, _ = design(panel, frac)
    result = trial(x, y, w, fam, form, seed)
    save(archive(*job), result, check)
    print(*job, result["status"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("--worker", type=int, nargs=2, metavar=("INDEX", "COUNT"))
    p.add_argument("--check", action="store_true")
    p.add_argument("--refit", action="store_true")
    vals = p.parse_args()
    if vals.control:
        control(vals.check, vals.refit)
    else:
        i, n = vals.worker
        if not 0 <= i < n:
            raise ValueError("Worker index")
        for item in list(jobs())[i::n]:
            run(item, vals.check)
