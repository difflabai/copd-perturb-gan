"""Two previously analyzed randomized airway contrasts on exactly the same gene panel."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import treated_score as treated
from breathing_predict import (
    CLASSES,
    COMP,
    DIRECT,
    METHODS,
    MODEL,
    ROOT,
    SOURCES,
    directions,
    lock,
    save,
)
from breathing_score import EPS, decision
from control_v21 import read

BUD = "FOR/BUD"
FLU = "fluticasone_6mo"
EXPECT = {
    BUD: ("GSE162120", 16, 20, "stratified"),
    FLU: ("GSE36221", 37, 16, "everyone"),
}


def studies(folder, disarm):
    selected = {}
    for key, stream in (
        (BUD, treated.randomized(disarm)),
        (FLU, treated.treatment(folder)),
    ):
        for q in stream:
            if q.key != key or not q.main:
                continue
            if (
                (q.series, q.n1, q.n0, q.subset) != EXPECT[key]
                or key in selected
                or len(q.data) != q.n0 + q.n1
                or not q.data.columns.is_unique
            ):
                raise ValueError("Wrong study or visit pairing")
            selected[key] = q
    if set(selected) != set(EXPECT):
        raise ValueError("Missing trial")
    return selected


def contrast(q, genes, axes):
    x = q.data[genes].to_numpy(float)
    x = x - x.mean(1, keepdims=True)
    toward = -np.stack(list(axes.values())).T
    w, leave, boot, _ = q.draws
    if len(boot) != 5000 or not np.isfinite(x).all() or len(x) != len(w):
        raise ValueError("Invalid paired differences or repeats")
    weights = np.vstack([w, boot, leave])
    np.testing.assert_allclose(weights.sum(1), 0, atol=1.0e-11)
    np.testing.assert_allclose(abs(weights).sum(1), 2, atol=1.0e-11)
    if not np.isfinite(toward).all() or not np.allclose(
        np.linalg.norm(toward, axis=0), 1
    ):
        raise ValueError("Invalid direction")
    gram = x @ x.T
    length = np.sqrt(((weights @ gram) * weights).sum(axis=1))
    if not (length > 0).all():
        raise ValueError("Undefined contrast")
    matched = weights @ (x @ toward) / length[:, None]
    if not np.isfinite(matched).all() or np.max(np.abs(matched)) > 1 + EPS:
        raise ValueError("Invalid cosine")
    # Direct materialization checks both the orientation and Gram identity.
    raw = w @ x
    np.testing.assert_allclose(
        matched[0], (raw / np.linalg.norm(raw)) @ toward, atol=EPS
    )
    return matched[0], matched[1 : len(boot) + 1], matched[len(boot) + 1 :]


def evaluate(fields, trials):
    genes = pd.Index(fields["genes"])
    for trial in trials.values():
        genes = genes.intersection(trial.data.columns, sort=False)
    if len(genes) < 8000:
        raise ValueError("Insufficient common coverage")
    axes = directions(fields, genes)
    keys = list(axes)
    rows = []
    contrasts = []
    for q in trials.values():
        estimate, boots, leave = contrast(q, genes, axes)
        for i, (source, method) in enumerate(keys):
            lo, hi = np.quantile(boots[:, i], [0.025, 0.975])
            rows.append(
                {
                    "study": q.series,
                    "arm": q.key,
                    "active": q.n1,
                    "reference_n": q.n0,
                    "genes": len(genes),
                    "resamples": len(boots),
                    "trained_on": source,
                    "method": method,
                    "cosine": estimate[i],
                    "lower": lo,
                    "upper": hi,
                    "omit_min": leave[:, i].min(),
                    "omit_max": leave[:, i].max(),
                }
            )
            if method == MODEL:
                for reference in (DIRECT, COMP):
                    j = keys.index((source, reference))
                    a, b = np.quantile(boots[:, i] - boots[:, j], [0.025, 0.975])
                    contrasts.append(
                        {
                            "study": q.series,
                            "trained_on": source,
                            "over": reference,
                            "difference": estimate[i] - estimate[j],
                            "lower": a,
                            "upper": b,
                        }
                    )
    return pd.DataFrame(rows), pd.DataFrame(contrasts)


def combined(out, signals):
    if (
        len(out) != len(EXPECT) * len(SOURCES) * len(METHODS)
        or set(out.arm) != set(EXPECT)
        or out.duplicated(["arm", "trained_on", "method"]).any()
        or out.genes.nunique() != 1
        or not np.isfinite(out[["cosine", "lower", "upper"]]).all().all()
        or set(signals.tissue) != set(CLASSES)
        or signals.tissue.duplicated().any()
    ):
        raise ValueError("Incomplete comparison")
    results = []
    for row in signals.itertuples(index=False):
        trial = out[out.trained_on.eq(row.tissue) & out.method.eq(MODEL)]
        if len(trial) != 2:
            raise ValueError("Incomplete trials")
        passes = bool(trial.lower.gt(0).all())
        results.append(
            {
                "source": row.tissue,
                "breathing_signal": bool(row.signal),
                "both_trials": passes,
                "retain_signal_for_drug_test": passes and bool(row.signal),
                "prefer_generator": passes and bool(row.prefer_model),
            }
        )
    return pd.DataFrame(results)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("disarm", type=Path)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    t, v = evaluate(lock(), studies(a.data, a.disarm))
    result = combined(
        t, decision(read(ROOT / "correlations.csv"), read(ROOT / "advantages.csv"))
    )
    for f, x in (("inhalers.csv", t), ("gains.csv", v), ("answer.csv", result)):
        save(f, x, a.check)
    print(result.to_string(index=False))
