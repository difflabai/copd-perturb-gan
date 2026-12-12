"""Score the frozen quercetin panel and predict treated RNA from separate training donors."""

import argparse
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

from benchmark import HERE, NAMES, alternatives, directions, export, unit
from cohort import annotations, matrix, split, untreated
from vehicle import EXPOSURE, EXPOSURE_HASH

Q = "quercetin"
PANEL = "panel_mean"


def versions():
    # Require BOTH committed files before inspecting either outcome.
    for root in (HERE, HERE / "extended"):
        for f in (
            "predicted.csv.gz",
            "coverage.csv",
            "retrieval.csv",
            "priorities.csv",
            "independent_priorities.csv",
        ):
            assert (root / f).is_file()
    v = {
        label: pd.read_csv(root / "predicted.csv.gz", index_col="gene")
        for label, root in [("cap_320", HERE), ("cap_8192", HERE / "extended")]
    }
    alternatives("", v["cap_320"], False)
    alternatives("extended/", v["cap_8192"], False)
    genes = v["cap_320"].index
    assert genes.is_unique and genes.equals(v["cap_8192"].index)
    lincs = pd.read_csv(HERE / "lincs.csv.gz", index_col="gene")
    assert genes.equals(lincs.index)
    return v, lincs


def match_arrays(first, second):
    # Center each probe across the eight untreated arrays to remove probe
    # brightness. Normalize each sample across probes for fingerprint matching.
    def signature(x):
        residual = x - x.mean(axis=1, keepdims=True)
        return unit(residual.T - residual.T.mean(axis=1, keepdims=True))

    a, b = first.values, second.loc[first.index, first.columns].values
    h = signature(a) @ signature(b).T
    ix = np.arange(len(h))
    return {
        "probes": len(first),
        "arrays": len(h),
        "exact_normalized_columns": (a == b).all(axis=0).sum(),
        "correct_best": (h.argmax(axis=1) == ix).sum(),
        "correct_reverse": (h.argmax(axis=0) == ix).sum(),
        "same_min": h.diagonal().min(),
        "same_median": np.median(h.diagonal()),
        "same_max": h.diagonal().max(),
        "other_max": h[~np.eye(len(h), dtype=bool)].max(),
    }


def checked_probes(earlier, later, assigned):
    """The larger series also reports rows without a unique symbol assignment."""
    if not earlier.is_unique or not later.is_unique or not assigned.is_unique:
        raise ValueError("Duplicate probe identifiers")
    if len(earlier.difference(later)) or len(assigned.difference(earlier)):
        raise ValueError("Every original probe and every assigned probe must be shared")
    return len(later.difference(earlier))


def experiment(folder):
    ids, x, probe = untreated(folder)
    mapping, y, test = matrix(folder, EXPOSURE, EXPOSURE_HASH)
    order = list(ids.index[8:])
    t = [name + "-Q" for name in order]
    assert len(order) == 8 and sorted(order + t) == sorted(mapping.index)
    assert set(x.index) == set(y.index)
    extra = checked_probes(probe.index, test.index, annotations(folder).index)
    assert (len(probe), len(test), len(x), extra) == (48226, 53617, 23623, 5391)
    old = x.iloc[:, :8]
    cases = x.loc[:, order]
    v = y.loc[x.index, order]
    q = y.loc[x.index, t].set_axis(order, axis=1)
    hashes = pd.read_csv(HERE / "vehicle_hashes.csv")
    np.testing.assert_array_equal(hashes.order, np.arange(1, 9))
    shared = hashes.same.to_numpy()
    assert np.array_equal(shared, hashes.earlier.eq(hashes.later).values)
    assert len(set(hashes.earlier) & set(hashes.later)) == int(shared.sum())
    info = match_arrays(probe[order], test.loc[probe.index, order])
    info["extra_unassigned_probes"] = extra
    info.update(
        {
            "same_accessions": len(set(ids) & set(mapping)),
            "raw_matches": shared.sum(),
            "symbols": len(x),
        }
    )
    return old, cases, v, q, shared, pd.DataFrame([info])


def ridge(vehicle, delta, train, test):
    # Predict the response conditional on the current donor's own vehicle.
    # Centering, scale, intercept and dual weights all use training donors only.
    assert len(set(train) & set(test)) == 0
    u = vehicle[train]
    center = u.mean(axis=0)
    s = u - center
    scale = np.sum(s * s) / len(s)
    assert scale > 0
    k = (s @ s.T) / scale
    assert np.isclose(np.diag(k).mean(), 1.0)
    coeff = np.linalg.solve(
        k + np.eye(len(s)), ((vehicle[test] - center) @ s.T / scale).T
    )
    mean = delta[train].mean(axis=0)
    return mean + coeff.T @ (delta[train] - mean)


def metric(truth, forecast):
    truth, forecast = np.broadcast_arrays(truth, forecast)
    assert truth.ndim == 2 and np.isfinite(forecast).all()
    denom = np.sum(truth**2, axis=1)
    assert (denom > 0).all()
    out = np.full(len(truth), np.nan)
    if np.any(forecast):
        out = np.sum(unit(truth) * unit(forecast), axis=1)
    return out, np.sum((truth - forecast) ** 2, axis=1) / denom


def learned(v, response):
    assert len(v) == len(response) == 8
    estimates = {
        name: np.zeros_like(response)
        for name in ("zero", "mean", "ridge", "constant_state")
    }
    rows = []
    for n in (2, 4, 6):
        for name, train, test in split():
            for sub in itertools.combinations(train, n):
                ids = np.array(sub)
                candidates = {
                    "mean": np.broadcast_to(
                        response[ids].mean(0), (len(test), response.shape[1])
                    ),
                    "ridge": ridge(v, response, ids, test),
                    "constant_state": (v[ids] + response[ids]).mean(0) - v[test],
                }
                for method, f in candidates.items():
                    cos, err = metric(response[test], f)
                    rows.append(
                        {
                            "training": n,
                            "method": method,
                            "fold": name,
                            "cosine": cos.mean(),
                            "error": err.mean(),
                        }
                    )
                    if n == 6:
                        estimates[method][test] = f
    data = pd.DataFrame(rows)
    assert len(data) == 4 * (15 + 15 + 1) * 3
    folds = data.groupby(["training", "method", "fold"], as_index=False)[
        ["cosine", "error"]
    ].mean()
    tab = folds.groupby(["training", "method"], as_index=False)[
        ["cosine", "error"]
    ].mean()
    tab["subsets_per_fold"] = tab.training.map({2: 15, 4: 15, 6: 1})
    return estimates, tab


def resamples():
    return np.random.default_rng(8243).integers(0, 4, (10000, 4))


def compare(a, b):
    dif = a - b
    assert dif.shape == (8,) and np.isfinite(dif).all()
    blocks = dif.reshape(4, 2).mean(axis=1)
    low, high = np.quantile(blocks[resamples()].mean(1), [0.025, 0.975])
    return {
        "mean": dif.mean(),
        "lower": low,
        "upper": high,
        "donor_wins": int((dif > 0).sum()),
        "pair_wins": int((blocks > 0).sum()),
    }


def projections(untreated_mean, case, v, q):
    rows = {}
    n = {}
    complete = {}
    for name, train, test in split():
        dx = (q - v).iloc[:, test]
        for label, t in directions(name, extra=True).items():
            t = t.dropna()
            genes = t.index.intersection(dx.index)
            y = dx.loc[genes].values.T
            w = unit(-t.loc[genes].values)
            score = y @ w
            cosine = unit(y) @ w
            n.setdefault(label, []).append((len(genes), np.count_nonzero(w)))
            r = rows.setdefault(label, np.zeros((2, 8)))
            r[0, test] = score
            r[1, test] = cosine
        for tag, d in [("healthy", untreated_mean), ("COPD", case)]:
            ref = d.iloc[:, train].mean(1).values
            pre = np.linalg.norm(v.iloc[:, test].values.T - ref, axis=1)
            post = np.linalg.norm(q.iloc[:, test].values.T - ref, axis=1)
            complete.setdefault(tag, np.zeros((2, 8)))[:, test] = np.stack([pre, post])
    signs = np.array(list(itertools.product([-1.0, 1.0], repeat=8)))
    results = []
    for label, z in rows.items():
        score, c = z
        null = signs @ score / 8.0
        p = (np.abs(null) >= abs(score.mean()) - 1e-12).mean()
        counts = np.asarray(n[label])
        results.append(
            {
                "direction": label,
                "sites_min": counts[:, 0].min(),
                "sites_max": counts[:, 0].max(),
                "nonzero_min": counts[:, 1].min(),
                "nonzero_max": counts[:, 1].max(),
                "closer_sign": (score > 0).sum(),
                "mean_projection": score.mean(),
                "mean_cosine": c.mean(),
                "signflip_count": round(p * 256),
                "p": p,
            }
        )
    gaps = []
    for a, b in itertools.combinations(rows, 2):
        common = {"a": a, "b": b}
        for k, metric_name in enumerate(("projection", "cosine")):
            gaps.append(
                {**common, "measure": metric_name, **compare(rows[a][k], rows[b][k])}
            )
    dist = []
    for label, (pre, post) in complete.items():
        dist.append(
            {
                "training_mean": label,
                "vehicle": pre.mean(),
                "treated": post.mean(),
                **compare(pre, post),
            }
        )
    return pd.DataFrame(results), pd.DataFrame(gaps), pd.DataFrame(dist)


def panel_scores(frame, genes, truth):
    vals = {k: np.zeros_like(truth) for k in NAMES + [PANEL]}
    for name, _, test in split():
        x = frame.loc[genes, [name + "_" + k for k in NAMES]].values.T / np.log(2.0)
        for key, r in zip(NAMES, x, strict=True):
            vals[key][test] = r
        vals[PANEL][test] = x.mean(0)
    return {k: metric(truth, v) for k, v in vals.items()}


def choose(scores, names, idx):
    values = pd.Series({key: scores[key][0][idx].mean() for key in names})
    return values.rank(ascending=False, method="average")


def report(versions, lincs, learned, truth, shared):
    names = [k for k in NAMES if k != "apigenin"]
    common = {k: metric(truth, f) for k, f in learned.items()}
    estimates = {s: panel_scores(d, lincs.index, truth) for s, d in versions.items()}
    for group in ("all", "lung"):
        estimates["lincs_" + group] = {
            k.split("_", 1)[1]: (metric(truth, lincs[k].values)[0], np.full(8, np.nan))
            for k in lincs
            if k.startswith(group + "_")
        }
    assert set(estimates["lincs_all"]) == set(names)
    sets = {"eight": NAMES, "seven": names, "lung": list(estimates["lincs_lung"])}
    assert len(sets["lung"]) == 4 and Q in sets["lung"]
    keep = np.flatnonzero(~shared)
    scopes = {"all": np.arange(8), **{"drop_" + i: train for i, train, _ in split()}}
    if len(set(keep // 2)) >= 2:
        scopes["no_shared"] = keep
    accuracy = []
    omitted = []
    for src, scores in {**estimates, "within": common}.items():
        for name, (cos, err) in scores.items():
            accuracy.append(
                {
                    "method": src,
                    "name": name,
                    "cosine": cos.mean(),
                    "positive": (cos > 0).sum() if np.isfinite(cos).all() else np.nan,
                    "error": err.mean(),
                    "beats_zero": (err < 1).sum() if np.isfinite(err).all() else np.nan,
                }
            )
        for size, options in sets.items():
            if not set(options) <= set(scores):
                continue
            for scope, idx in scopes.items():
                r = choose(scores, options, idx)
                for k in options:
                    omitted.append(
                        {
                            "method": src,
                            "panel": size,
                            "scope": scope,
                            "n": len(idx),
                            "name": k,
                            "rank": r[k],
                            "cosine": scores[k][0][idx].mean(),
                            "error": scores[k][1][idx].mean(),
                        }
                    )
    allranks = pd.DataFrame(omitted)
    contrasts = []
    calls = []
    for tag in versions:
        own = estimates[tag]
        gaps = {}
        for baseline, t in {
            **common,
            PANEL: own[PANEL],
            "lincs_all": estimates["lincs_all"][Q],
            "lincs_lung": estimates["lincs_lung"][Q],
            **{k: v for k, v in own.items() if k not in [Q, PANEL]},
        }.items():
            a, b = own[Q]
            for what, u, w in (("cosine", a, t[0]), ("error_reduction", t[1], b)):
                if np.isfinite(u).all() and np.isfinite(w).all():
                    row = compare(u, w)
                    contrasts.append(
                        {"method": tag, "against": baseline, "measure": what, **row}
                    )
                    gaps[baseline, what] = row
        r = choose(own, NAMES, np.arange(8))
        checks = {
            "first": r[Q] == 1,
            "positive": own[Q][0].mean() > 0,
            "panel_lower_positive": gaps[PANEL, "cosine"]["lower"] > 0,
            "error_at_most_zero": own[Q][1].mean() <= 1,
            "mean_cosine_ok": gaps["mean", "cosine"]["mean"] >= 0,
            "mean_error_ok": gaps["mean", "error_reduction"]["mean"] >= 0,
        }
        calls.append({"method": tag, **checks, "passes": all(checks.values())})
    for tag in ("ridge", "constant_state"):
        for baseline in ("mean", "constant_state", "zero"):
            if tag == baseline:
                continue
            a, b = common[tag]
            x, y = common[baseline]
            if baseline != "zero":
                contrasts.append(
                    {
                        "method": tag,
                        "against": baseline,
                        "measure": "cosine",
                        **compare(a, x),
                    }
                )
            contrasts.append(
                {
                    "method": tag,
                    "against": baseline,
                    "measure": "error_reduction",
                    **compare(y, b),
                }
            )
    return (
        pd.DataFrame(accuracy),
        allranks,
        pd.DataFrame(contrasts),
        pd.DataFrame(calls),
    )


def main(folder, write):
    v, lincs = versions()
    normal, cases, vehicle, treated, shared, check = experiment(folder)
    genes = lincs.index
    assert set(genes) <= set(vehicle.index)
    answer = (treated - vehicle).loc[genes].values.T
    check["scored"] = len(genes)
    estimates, curve = learned(vehicle.loc[genes].values.T, answer)
    result, ranks, contrasts, passed = report(v, lincs, estimates, answer, shared)
    proj, gaps, dist = projections(normal, cases, vehicle, treated)
    for name, df in {
        "overlap": check,
        "curve": curve,
        "accuracy": result,
        "ranks": ranks,
        "contrasts": contrasts,
        "passed": passed,
        "toward": proj,
        "direction_gaps": gaps,
        "distances": dist,
    }.items():
        export(name + ".csv", df, write)
    for frame in (check, result, passed, proj, dist, curve):
        print(frame.round(5).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.folder, args.write)
