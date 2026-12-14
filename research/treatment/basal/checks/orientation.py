"""Compare biological and technical features using the same held pair assignments."""

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benchmark import NAMES, unit
from cohort import matrix, split
from evaluate import PANEL, Q, experiment, panel_scores, versions

from read_cel import EXPOSURE, EXPOSURE_HASH, save


def controls(folder):
    ids = {"neg_control": [], "pos_control": []}
    with (folder / "GPL17692.txt").open() as f:
        for row in f:
            if row.startswith("!platform_table_begin"):
                break
        header = next(f).strip().split("\t")
        col = header.index("mrna_assignment")
        for row in f:
            if row.startswith("!platform_table_end"):
                break
            data = row.split("\t", col + 1)
            terms = data[col].split(" // ")
            if len(terms) > 2 and terms[2] in ids:
                ids[terms[2]].append(data[0])
    return ids


def classify(delta):
    # Signed Gram products are exactly the refitted training-mean cosines.
    s = np.array(list(itertools.product((1.0, -1.0), repeat=8)))
    assert len(delta) == 8 and np.isfinite(delta).all()
    k = delta @ delta.T
    values = np.zeros_like(s)
    for _, tr, te in split():
        w = s[:, tr]
        numer = (w @ k[np.ix_(tr, te)]) * s[:, te]
        den = np.sqrt(
            np.maximum((w @ k[np.ix_(tr, tr)] * w).sum(1), 0)[:, None] * np.diag(k)[te]
        )
        values[:, te] = np.divide(numer, den, out=np.zeros_like(den), where=den > 1e-10)
    out = values.mean(1)
    hits = ((values > 1e-10) + 0.5 * (abs(values) <= 1e-10)).sum(1)
    # Verify observed orientation via the original arrays instead of the Gram matrix.
    scores = []
    for _, tr, te in split():
        a = delta[tr].mean(0)
        b = delta[te]
        if np.linalg.norm(a) > 1e-10 and (np.linalg.norm(b, axis=1) > 1e-10).all():
            scores.append(unit(b) @ unit(a))
    if len(scores) == 4:
        np.testing.assert_allclose(np.concatenate(scores), values[0], atol=1e-8)
    return {
        "features": delta.shape[1],
        "cosine": out[0],
        "tail": (out >= out[0] - 1e-10).sum(),
        "p": (out >= out[0] - 1e-10).mean(),
        "hits": hits[0],
        "hit_tail": (hits >= hits[0]).sum(),
        "hit_p": (hits >= hits[0]).mean(),
    }


def fingerprint(before, after):
    a, b = [unit((x - x.mean(axis=1, keepdims=True)).T) for x in (before, after)]
    sim = a @ b.T
    order = np.arange(8)
    alloc = np.array(list(itertools.permutations(order)))
    avg = sim[order, alloc].mean(1)
    assert np.isclose(avg[0], np.trace(sim) / 8)
    return {
        "observed": avg[0],
        "correct_nearest": (sim.argmax(1) == order).sum(),
        "correct_reverse": (sim.argmax(0) == order).sum(),
        "permutations": len(avg),
        "reference_ge": (avg >= avg[0] - 1e-10).sum(),
        "p": (avg >= avg[0] - 1e-10).mean(),
    }


def univariate(name, x, y):
    pairs = y - x
    return {
        "feature": name,
        "n": len(pairs),
        "vehicle_mean": x.mean(),
        "treated_mean": y.mean(),
        "mean_change": pairs.mean(),
        "positive": (pairs > 0).sum(),
        "vehicle_spread": x.std(ddof=1),
        "treated_spread": y.std(ddof=1),
    }


def profile_scale(x):
    return x.rank(axis=0, method="average", pct=True)


def technical(folder):
    vmodels, _ = versions()
    _normal, _cases, vehicle, q, _reused, _header = experiment(folder)
    _, _, all_values = matrix(folder, EXPOSURE, EXPOSURE_HASH)
    cv = vehicle.columns.tolist()
    cq = [p + "-Q" for p in cv]
    ids = controls(folder)
    tables = {}
    out = {}
    tests = []
    univ = []
    for key, rows in ids.items():
        assert rows and len(set(rows)) == len(rows)
        keep = all_values.index.intersection(rows)
        assert len(keep) > 0
        data = all_values.loc[keep, cv + cq].to_numpy().T
        med = np.median(data, axis=1)
        univ.append(univariate(key + "_median", med[:8], med[8:]))
        for name, z in [
            ("all", data),
            ("median", med[:, None]),
            ("remove_median", data - med[:, None]),
        ]:
            tests.append(
                {
                    "features_from": key,
                    "transform": name,
                    "annotated": len(rows),
                    **classify(z[8:] - z[:8]),
                }
            )
    for name, z in [
        ("genes", pd.concat([vehicle, q], axis=1).values.T),
        (
            "ranked",
            pd.concat([profile_scale(vehicle), profile_scale(q)], axis=1).values.T,
        ),
    ]:
        tests.append(
            {
                "features_from": name,
                "transform": "all",
                "annotated": len(z[0]),
                **classify(z[8:] - z[:8]),
            }
        )
        out[name] = (z[:8].T, z[8:].T)
        if name == "genes":
            for key, x in [
                ("median", np.median(z, 1)),
                ("IQR", np.diff(np.quantile(z, [0.25, 0.75], axis=1), axis=0)[0]),
                ("sd", z.std(1)),
                (
                    "distance_from_mean",
                    np.r_[
                        np.linalg.norm(z[:8] - z[:8].mean(0), axis=1),
                        np.linalg.norm(z[8:] - z[8:].mean(0), axis=1),
                    ],
                ),
            ]:
                univ.append(univariate(key, x[:8], x[8:]))
    tables["orientation"] = pd.DataFrame(tests)
    tables["dynamic_range"] = pd.DataFrame(univ)
    tables["pairing"] = pd.DataFrame(
        [{"features": n, **fingerprint(a, b)} for n, (a, b) in out.items()]
    )
    ranks = []
    for method, pred in vmodels.items():
        genes = pred.index
        truth = (
            profile_scale(q.loc[genes]) - profile_scale(vehicle.loc[genes])
        ).values.T
        scores = panel_scores(pred, genes, truth)
        order = pd.Series({k: scores[k][0].mean() for k in NAMES}).rank(ascending=False)
        for k in [*NAMES, PANEL]:
            a = scores[k][0]
            ranks.append(
                {
                    "method": method,
                    "name": k,
                    "rank": order.get(k, np.nan),
                    "cosine": a.mean(),
                    "positive": (a > 0).sum(),
                }
            )
        assert Q in order
    tables["rank_scale"] = pd.DataFrame(ranks)
    return tables


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for k, t in technical(args.folder).items():
        save(k + ".csv", t, args.write)
        if k == "rank_scale":
            t = t[t.name.isin([Q, PANEL])]
        print(t.round(5).to_string(index=False))
