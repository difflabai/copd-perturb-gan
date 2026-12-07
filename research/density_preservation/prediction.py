"""Fit and freeze ALZ Unified v17 and empirical predictions using initial RAPID scans."""

import argparse
import hashlib
import json
import sys

import numpy as np
from profiles import ROOT


def scans(name):
    data = np.genfromtxt(
        ROOT / f"{name}.csv", delimiter=",", names=True, dtype=None, encoding="utf8"
    )
    return {int(i): data[data["panel_id"] == i] for i in np.unique(data["panel_id"])}


def initial_fits():
    records = scans("initial")
    result = {}
    for arm in ("placebo", "active"):
        ids = sorted(i for i, r in records.items() if r["initial_arm"][0] == arm)
        for j, i in enumerate(ids):
            r = records[i]
            day = r["day"]
            y = r["density"]
            if len(day) < 2 or np.ptp(day) < 180:
                continue
            yrs = (day - 720) / 365.25
            slope, intercept = np.polyfit(yrs, y, 1)
            landmark = int(np.argmin(abs(day - 720)))
            result[i] = {
                "fold": j % 4,
                "group": int(arm == "active"),
                "slope": slope,
                "sxx": sum((yrs - yrs.mean()) ** 2),
                "sse": sum((y - intercept - slope * yrs) ** 2),
                "df": len(day) - 2,
                "day": day[landmark],
                "anchor": y[landmark],
                "fitted_anchor": intercept + slope * yrs[landmark],
            }
    return result


def save(name, obj, write):
    content = json.dumps(obj, indent=2, allow_nan=False) + "\n"
    file = ROOT / name
    if write:
        file.write_text(content)
    elif file.read_text() != content:
        raise ValueError("Output differs: " + name)


def train(variant, seed, fold, write):
    from importlib.metadata import version

    import torch

    sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
    from train import (
        ALZ_SPEC_SHA256,
        SPEC_FILE,
        ConditionalPGAN,
        NormalNoiseManipulator,
        TrainingSettings,
        check_pypi,
        seeded_cpu_rng,
    )

    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_text())
    assert (
        hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
        and version("particlegan") == spec["release"]
    )
    check_pypi(spec)
    ids, rows = zip(
        *[(i, r) for i, r in initial_fits().items() if r["fold"] != fold], strict=True
    )
    slopes = np.array([r["slope"] for r in rows])
    labels = np.array([r["group"] for r in rows])
    assert min(np.bincount(labels, minlength=2)) >= 2
    center, scale = slopes.mean(), slopes.std()
    archive = {
        "train_ids": ids,
        "center": center,
        "scale": scale,
        "initial_sha256": np.array(
            hashlib.sha256((ROOT / "initial.csv").read_bytes()).hexdigest()
        ),
    }
    cfg = spec["variants"][variant].copy()
    lr = cfg.pop("lr")
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            2,
            seed,
            learning_rate=lr,
            recipe_name=spec["recipe"],
            settings=TrainingSettings(**spec["settings"], **cfg),
        )

        def capture(step):
            if step not in (750, 1500, spec["updates"]):
                return
            (noise,) = [
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            ]
            sigma = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [model.sample(j, 4096, seed=8003 + seed) for j in (0, 1)]
                )
            finally:
                noise.sigma = sigma
            assert np.isfinite(draws).all()
            archive[f"slope_{step}"] = (
                draws.mean(axis=(1, 2), dtype=np.float64) * scale + center
            )
            if step == spec["updates"]:
                archive["draws"] = draws

        model.fit(
            ((slopes - center) / scale)[:, None],
            labels,
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == spec["updates"]
        for name, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in module.state_dict().items():
                archive[f"{name}.{k}"] = (
                    v.detach().cpu().numpy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    file = ROOT / "weights" / f"{variant}-{seed}-{fold}.npz"
    if write:
        file.parent.mkdir(exist_ok=True)
        np.savez_compressed(file, **archive)
    else:
        with np.load(file, allow_pickle=False) as saved:
            assert set(saved.files) == set(archive) and all(
                np.array_equal(v, saved[k]) for k, v in archive.items()
            )
    print(variant, seed, fold, archive["slope_3000"], flush=True)


def personalize(means, reliability, row):
    return means[1] + reliability * (row["slope"] - means[row["group"]])


def freeze():
    records = initial_fits()
    result = {}
    for fold in range(4):
        training = {i: r for i, r in records.items() if r["fold"] != fold}
        y = np.array([r["slope"] for r in training.values()])
        g = np.array([r["group"] for r in training.values()])
        mu = np.array([np.mean(y[g == j]) for j in (0, 1)])
        sigma2 = sum(r["sse"] for r in training.values()) / sum(
            r["df"] for r in training.values()
        )
        # Weighted correction for heteroscedastic slope noise in each residual sum of squares.
        v = np.array([sigma2 / r["sxx"] for r in training.values()])
        noise_ss = sum((1 - 1 / sum(g == j)) * sum(v[g == j]) for j in (0, 1))
        tau2 = max(0.0, (sum((y - mu[g]) ** 2) - noise_ss) / (len(y) - 2))
        pg = {}
        for variant in ("primary", "challenger"):
            for step in (750, 1500, 3000):
                means = []
                for seed in (22, 251):
                    with np.load(
                        ROOT / "weights" / f"{variant}-{seed}-{fold}.npz",
                        allow_pickle=False,
                    ) as z:
                        assert set(z["train_ids"]) == set(training)
                        means.append(z[f"slope_{step}"])
                pg[f"{variant}_{step}"] = np.mean(means, axis=0)
        for i, r in records.items():
            if r["fold"] != fold or abs(r["day"] - 720) > 60:
                continue
            rel = tau2 / (tau2 + sigma2 / r["sxx"])

            est = {
                "persistence": 0.0,
                "individual": r["slope"],
                "active_mean": mu[1],
                "active_median": float(np.median(y[g == 1])),
                "empirical_bayes": personalize(mu, rel, r),
            }
            for k, means in pg.items():
                est[k] = personalize(means, rel, r)
                est["group_" + k] = means[1]
            result[str(i)] = {
                "fold": fold,
                "initial_arm": r["group"],
                "anchor_day": r["day"],
                "anchor": r["anchor"],
                "fitted_anchor": r["fitted_anchor"],
                "sigma2": sigma2,
                "tau2": tau2,
                "reliability": rel,
                "slopes": est,
            }
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    tr = sub.add_parser("train")
    tr.add_argument("variant", choices=["primary", "challenger"])
    tr.add_argument("seed", type=int, choices=(22, 251))
    tr.add_argument("fold", type=int, choices=range(4))
    for s in (tr, sub.add_parser("freeze")):
        s.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.action == "train":
        train(a.variant, a.seed, a.fold, a.write)
    else:
        save("forecasts.json", freeze(), a.write)
        print("Verified initial-phase predictions at both anchors")
