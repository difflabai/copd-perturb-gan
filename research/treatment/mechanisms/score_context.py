"""Score frozen same-drug forecasts on matching lines. Only after all lists are fixed."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from enrol import loaded, save
from forecast import SIZES
from represent import tensor_digest
from responses import average, norm, raw, score_dir
from same_drug import CHECKS, MAIN, MEAN, PAIRS, RULES, file, overlap, tag

HERE = Path(__file__).resolve().parent


def boot(families, draws=5000):
    # Positive integer weights for selected whole families. Equal contribution per molecule.
    _, indices = np.unique(np.asarray(families), return_inverse=True)
    n = max(indices) + 1
    ix = np.random.default_rng(971).integers(n, size=(draws, n))
    take = np.arange(draws)[:, None] * n + ix
    w = np.bincount(take.ravel(), minlength=draws * n).reshape(draws, n)[:, indices]
    return w / w.sum(1, keepdims=True)


def cose(x, y):
    return (norm(x) * norm(y)).sum(axis=1)


def sign_score(x, y, axis):
    # Subset and demean the fixed direction. Keep the full-line normalization on the observations.
    pv = x @ axis
    true = y @ axis
    ok = abs(true) > 1e-12
    if not ok.any():
        return None
    pv = np.where(abs(pv[ok]) <= 1e-12, 0, pv[ok])
    return np.mean((1 + np.sign(pv) * np.sign(true[ok])) / 2)


def score(pred, actual, families, axes, size):
    if (
        set(pred) != set(RULES)
        or not np.isfinite(actual).all()
        or any(
            x.shape != actual.shape or not np.isfinite(x).all() for x in pred.values()
        )
    ):
        raise ValueError("Incomplete predictions or outcomes")
    errors = {k: ((v - actual) ** 2).mean(axis=1) for k, v in pred.items()}
    w = boot(families)
    out = []
    base = pred[MEAN]
    for name, x in pred.items():
        loss = errors[name]
        improvement = loss - errors[MAIN]
        ci = np.quantile(w @ improvement, [0.025, 0.975])
        aligned = cose(x - base, actual - base)
        out.append(
            {
                "size": size,
                "method": name,
                "n": len(actual),
                "families": len(set(families)),
                "mse": loss.mean(),
                "mean_cosine": cose(x, actual).mean(),
                "after_mean_cosine": aligned.mean(),
                "zero_predictions": int(np.sum(np.linalg.norm(x, axis=1) < 1e-12)),
                "zero_targets": int(np.sum(np.linalg.norm(actual, axis=1) < 1e-12)),
                "reduction_vs_mean": 1 - loss.mean() / errors[MEAN].mean()
                if errors[MEAN].mean() > 0
                else None,
                "advantage_of_primary": improvement.mean(),
                "gain_fraction": improvement.mean() / loss.mean()
                if loss.mean() > 0
                else None,
                "gain_low": ci[0],
                "gain_high": ci[1],
                "sign_first": sign_score(x, actual, axes[0]),
                "sign_second": sign_score(x, actual, axes[1]),
            }
        )
    return pd.DataFrame(out)


def evaluate(pair, frames, values, write):
    t, _ = overlap(pair, {k: loaded(k) for k in pair})
    q = t.loc[t.test, ["key", "name", "family"]]
    dest = HERE / ("pair-" + tag(pair))
    save(dest / "compounds.csv", q, False)
    y, z = [average(values, frames[d], q.key, "target") for d in pair]
    contrast = y - z
    resolved = np.isfinite(contrast).all(axis=1)
    if not resolved.any():
        raise ValueError("No targets")
    axes = [score_dir(d, values.columns) for d in pair]
    common = np.isfinite(axes[0]) & np.isfinite(axes[1])
    design = []
    for raw_axis in axes:
        a = np.zeros(len(raw_axis))
        a[common] = raw_axis[common] - raw_axis[common].mean()
        if np.linalg.norm(a) == 0:
            raise ValueError("Axis missing")
        design.append(a / np.linalg.norm(a))
    audit = pd.read_csv(dest / "predicted.csv", keep_default_na=False).set_index(
        ["size", "method"], verify_integrity=True
    )
    if set(audit.index) != {(s, m) for s in SIZES for m in RULES}:
        raise ValueError("Missing records")
    summary = []
    info = q.assign(
        resolved=resolved,
        paired_cosine=cose(y, z),
        actual_norm=np.linalg.norm(contrast, axis=1),
    )
    with np.load(file(pair), allow_pickle=False) as cache:
        for size in SIZES:
            pred = {}
            for method in RULES:
                x = cache[str(size) + "__" + method]
                if (
                    tensor_digest(x) != audit.at[(size, method), "forecast"]
                    or x.shape != contrast.shape
                ):
                    raise ValueError("Forecast hash mismatch")
                pred[method] = x[resolved]
                if size == 1:
                    info[method] = np.mean((contrast - x) ** 2, axis=1)
            summary.append(
                score(
                    pred,
                    contrast[resolved],
                    q.family.to_numpy()[resolved],
                    design,
                    size,
                )
            )
    stats = pd.concat(summary, ignore_index=True)
    save(dest / "observed.csv", info, write)
    save(dest / "comparison.csv", stats, write)
    at = stats[stats["size"] == 1].set_index("method", verify_integrity=True)
    rank = at.loc[list(CHECKS)]
    print(tag(pair), float(at.loc[MAIN, "mse"]), rank.gain_fraction.min(), flush=True)
    return {
        "pair": tag(pair),
        "n": int(resolved.sum()),
        "missing": int((~resolved).sum()),
        "genes": int(common.sum()),
        "median_same_drug_cosine": float(info.paired_cosine.median()),
        "gain": float(rank.gain_fraction.min()),
        "lower": float(rank.gain_low.min()),
        "residual": float(at.loc[MAIN, "after_mean_cosine"]),
    }


def gate(rows):
    first, *checks = rows
    if [r["pair"] for r in rows] != [tag(x) for x in PAIRS]:
        raise ValueError("Pairs changed")
    passed = (
        first["gain"] >= 0.01
        and first["lower"] > 0
        and first["residual"] > 0
        and any(x["gain"] > 0 for x in checks)
    )
    return {"supports_transfer_retest": bool(passed), "pairs": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    f, x = raw(True)
    report = gate([evaluate(pair, f, x, a.write) for pair in PAIRS])
    save(HERE / "context_results.json", report, a.write)
