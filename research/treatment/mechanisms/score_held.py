"""Adjudicate precommitted forecasts against reserved LINCS response and PRISM checks."""

import argparse
import itertools
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import growth
from enrol import CACHE, PROJECTS, loaded, place, save
from forecast import BLIND, FP, FULL, MAIN, OBS, SIZES, SLOTS, tensor_digest
from responses import area, average, opposition, raw, score_dir, standard

PC3 = "Measured in PC3"


def readable(x, axis):
    common = x[:, np.isfinite(axis)]
    return np.isfinite(x).all(axis=1) & (np.ptp(common, axis=1) > 0)


def binary(y, threshold):
    return np.where(np.isfinite(y), np.where(y > threshold, "pass", "fail"), "unknown")


def agreement(x, y):
    if x.shape != y.shape:
        raise ValueError("Different profiles")
    return np.sum(standard(x) * standard(y), axis=1)


def residual(x, z, axis):
    use = np.isfinite(axis)
    a = standard(x[:, use])
    b = standard(z[:, use])
    v = a - np.sum(a * b, axis=1)[:, None] * b
    valid = (np.linalg.norm(v, axis=1) > 1e-10) & readable(z, axis) & readable(x, axis)
    return np.where(valid, opposition(v, axis[use]), np.nan)


def draws(family, reps=5000):
    """Whole-family bootstrap as counts, applying one weight to every member."""
    names, ix = np.unique(np.asarray(family), return_inverse=True)
    n = len(names)
    if not n:
        raise ValueError("No measured families")
    gen = np.random.default_rng(731)
    samples = gen.integers(n, size=(reps, n))
    hist = np.zeros((reps, n), dtype=np.int32)
    np.add.at(hist, (np.arange(reps)[:, None], samples), 1)
    a = hist[:, ix].astype(float)
    return a / a.sum(axis=1, keepdims=True)


def pick(values, keys):
    if not np.isfinite(values).all() or len(values) != len(set(keys)):
        raise ValueError("Ambiguous prediction")
    return np.lexsort((np.asarray(keys, dtype=str), -np.asarray(values)))[:SLOTS]


def ranking(predicted, observed):
    known = np.isfinite(observed)
    v = predicted[known]
    w = observed[known]
    if len(w) < 2 or np.ptp(v) == 0 or np.ptp(w) == 0:
        return np.nan
    return float(spearmanr(v, w).statistic)


def check_data(d, keys, axis):
    table = pd.read_csv(
        place(d) / "forecast.csv", float_precision="round_trip"
    ).set_index(["fraction", "method"], verify_integrity=True)
    want = {(frac, k) for frac in SIZES for k in FULL}
    if set(table.index) != want:
        raise ValueError("Missing learning curve")
    rank = pd.read_csv(
        place(d) / "ranking.csv", float_precision="round_trip", keep_default_na=False
    )
    np.testing.assert_array_equal(rank.key, keys)
    picks = json.loads((area(d) / "picks.json").read_text())
    by = {s: {} for s in SIZES}
    with np.load(CACHE / (d + "-forecasts.npz"), allow_pickle=False) as ar:
        for (size, key), rec in table.iterrows():
            x = ar[f"{size}__{key}"]
            if (
                x.shape != (len(keys), len(axis))
                or not np.isfinite(x).all()
                or tensor_digest(x) != rec.sha256
            ):
                raise ValueError("Predictions changed")
            by[size][key] = x
            if size == 1:
                values = opposition(x, axis)
                np.testing.assert_array_equal(values, rank[key])
                if keys[pick(values, keys)].tolist() != picks[key]:
                    raise ValueError("Top ten changed")
    full = table.loc[1.0].threshold.unique()
    if len(full) != 1 or not (0.05 <= full[0] < 1):
        raise ValueError("Missing cutoff")
    return by, float(full[0])


def judged(panel, axis, truth, threshold, family, flags):
    y, lo, pc = [truth[k] for k in ("target", "lower", "other")]
    t = panel[["key", "name", "family"]].copy().set_index("key", verify_integrity=True)
    for key, v in [("target", y), ("lower", lo), ("PC3", pc)]:
        x = np.where(readable(v, axis), opposition(v, axis), np.nan)
        t[key] = x
        t[key + "_outcome"] = binary(x, threshold)
        if key != "target":
            t[key + "_cosine"] = agreement(y, v)
            t[key + "_positive"] = np.where(
                np.isfinite(x), np.where(x > 0, "yes", "no"), "unknown"
            )
    t["PC3_residual"] = residual(y, pc, axis)
    np.testing.assert_array_equal(t.index, flags.index)
    np.testing.assert_array_equal(t.family, family)
    t = t.join(flags, validate="1:1")
    t["supported"] = t.target_outcome.eq("pass") & t.lower_outcome.eq("pass")
    t["check_first"] = t.supported & t.growth.eq("clear")
    return t.reset_index()


def performance(pool, fraction, t, x, pred, axis, threshold, do_picks):
    known = readable(x, axis)
    y = x[known]
    scores = t.target.to_numpy(float)
    if not (
        np.array_equal(known, np.isfinite(scores))
        and np.array_equal(t.target_outcome, binary(scores, threshold))
    ):
        raise ValueError("Missingness discrepancy")
    w = draws(t.family.to_numpy()[known])
    errors = {k: np.mean((v[known] - y) ** 2, axis=1) for k, v in pred.items()}
    held_scores = {k: opposition(v, axis) for k, v in pred.items()}
    nominees = {k: pick(v, t.key) for k, v in held_scores.items()}
    primary = errors[MAIN]
    out = []
    n_hits = int((scores > threshold).sum())
    for key, v in pred.items():
        diff = errors[key] - primary
        low, high = np.quantile(w @ diff, [0.025, 0.975])
        row = {
            "pool": pool,
            "fraction": fraction,
            "method": key,
            "eligible": len(t),
            "known": int(known.sum()),
            "families": t.loc[known, "family"].nunique(),
            "available_hits": n_hits,
            "mse": errors[key].mean(),
            "mean_cosine": agreement(v[known], y).mean(),
            "spearman": ranking(held_scores[key], scores),
            "reduction": diff.mean(),
            "low": low,
            "high": high,
            "relative_reduction": diff.mean() / errors[key].mean()
            if errors[key].mean()
            else np.nan,
        }
        if do_picks:
            s = t.iloc[nominees[key]]
            row.update(
                slots=len(s),
                picked_families=s.family.nunique(),
                shared_with_linked=len(set(nominees[MAIN]) & set(nominees[key])),
                hits=int(s.target_outcome.eq("pass").sum()),
                unresolved=int(s.target_outcome.eq("unknown").sum()),
                expected_hits=len(s) * n_hits / len(t),
                lower_supported=int(s.supported.sum()),
                warnings=int(s.growth.eq("warning").sum()),
                checks_clear=int(s.check_first.sum()),
            )
        out.append(row)
    return pd.DataFrame(out), nominees


def decision(primary):
    results = primary.set_index("method", verify_integrity=True)
    if (
        set(results.index) != set(FULL)
        or set(results.fraction) != {1}
        or set(results.pool) != {"all"}
    ):
        raise ValueError("Invalid reference")
    main = int(results.loc[MAIN, "hits"])
    best = int(results.loc[list(BLIND), "hits"].max())
    direct = int(results.loc[OBS, "hits"])
    requirements = {
        "gain_two_vs_best": main - best >= 2,
        "gain_one_vs_measured": main - direct >= 1,
        "beats_fingerprint": bool(
            results.loc[FP, "reduction"] > 0 and results.loc[FP, "low"] > 0
        ),
        "beats_measured": bool(
            results.loc[OBS, "reduction"] > 0 and results.loc[OBS, "low"] > 0
        ),
    }
    return dict(
        linked_hits=main,
        best_context_free_hits=best,
        measured_state_hits=direct,
        **requirements,
        passes=all(requirements.values()),
    )


def intersections(nominees, t):
    rows = []
    for first, second in itertools.combinations(nominees, 2):
        i = set(nominees[first])
        j = set(nominees[second])
        common = t.iloc[sorted(i & j)]
        rows.append(
            {
                "method": first,
                "comparison": second,
                "shared_picks": len(common),
                "shared_hits": common.target_outcome.eq("pass").sum(),
                "family_overlap": len(
                    set(t.iloc[sorted(i)].family) & set(t.iloc[sorted(j)].family)
                ),
            }
        )
    return pd.DataFrame(rows)


def report(t):
    metrics = []
    for name, sel in [
        ("all", t.target_outcome.ne("unknown")),
        ("hit", t.target_outcome.eq("pass")),
        ("miss", t.target_outcome.eq("fail")),
        ("both doses", t.supported),
    ]:
        x = t[sel]
        measures = ["lower", "PC3"]
        r = {"group": name, "compounds": len(x), "families": x.family.nunique()}
        for k in measures:
            r[k + "_known"] = x[k].notna().sum()
            r[k + "_positive"] = x[k].gt(0).sum()
            r[k + "_hits"] = x[k + "_outcome"].eq("pass").sum()
            r[k + "_mean_cosine"] = x[k + "_cosine"].mean()
        r["residual_positive"] = x.PC3_residual.gt(0).sum()
        r["residual_known"] = x.PC3_residual.notna().sum()
        for indicator in ["cross_line", "A549", "growth"]:
            for value in ["clear", "warning", "unknown"]:
                r[indicator + "_" + value] = int(x[indicator].eq(value).sum())
        r["both_doses_without_growth_warning"] = int(x.check_first.sum())
        metrics.append(r)
    return pd.DataFrame(metrics)


def evaluate(d, info, matrix, prism, write):
    panel = loaded(d)
    t = panel.loc[panel.test].reset_index(drop=True)
    keys = t.key.to_numpy()
    if not info.test.all() or not set(info.key) == set(keys):
        raise ValueError("Trained-on labels")
    axis = score_dir(d, matrix.columns)
    by, threshold = check_data(d, keys, axis)
    truth = {
        use: average(matrix, info, keys, use) for use in ("target", "lower", "other")
    }
    flags = growth.profiles(d, keys, prism)
    observed = judged(t, axis, truth, threshold, t.family, flags)
    primary = truth["target"]
    results = []
    for f in SIZES:
        metrics, nominees = performance(
            "all", f, observed, primary, by[f], axis, threshold, f == 1
        )
        results.append(metrics)
    summary = decision(metrics)
    shared = intersections(nominees, observed)
    match = readable(primary, axis) & readable(truth["other"], axis)
    if match.sum() < SLOTS:
        raise ValueError("No viable paired panel")
    reference = {k: x[match] for k, x in by[1].items()}
    reference[PC3] = truth["other"][match]
    pc3, _ = performance(
        "paired PC3",
        1,
        observed[match].reset_index(drop=True),
        primary[match],
        reference,
        axis,
        threshold,
        True,
    )
    results.append(pc3)
    estimates = pd.concat(results, ignore_index=True)
    checks = report(observed)
    outcome = observed[["key", "target_outcome"]].rename(
        columns={"key": "id", "target_outcome": "outcome"}
    )
    top = observed[observed.target_outcome.eq("pass")].sort_values(
        ["check_first", "target", "key"], ascending=[False, False, True]
    )
    for name, table in [
        ("performance.csv", estimates),
        ("summary.json", summary),
        ("overlap.csv", shared),
        ("observed.csv", observed),
        ("hits.csv", top),
        ("checks.csv", checks),
    ]:
        save(place(d) / name, table, write)
    save(area(d) / "outcomes.csv", outcome, write)
    print(d, summary)
    print(
        metrics[["method", "hits", "warnings", "mse", "mean_cosine", "spearman"]]
        .round(7)
        .to_string(index=False)
    )
    print(checks.to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    test, values = raw(True)
    prism = growth.matrix()
    for s in PROJECTS:
        evaluate(s, test[s], values, prism, args.write)
