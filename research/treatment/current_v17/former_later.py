"""Recheck a retrospective signal for future loss in former smokers with COPD."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

import airway_response as response
import former_data as fd
import former_forecast as fc
import former_score as score
from control_v21 import read

GROUPS = {
    "former_copd": (0, 1, 33),
    "current_copd": (1, 1, 16),
    "former_control": (0, 0, 42),
    "current_control": (1, 0, 43),
}
FIRST = "former_copd"
SECOND = "current_copd"
# Columns are standardized separately in every training fold.
PRIMARY = fd.PRIMARY
MAIN = fc.PLUS


def inputs(src, disarm):
    genes, axes, _ = fd.frozen(src, disarm)
    directions = axes[fd.EXTERNAL]
    x, c, slope, *_ = fd.a.source.pp.load(src)
    m, t = fd.a.rep.same_study(src)[0]
    if (
        not m.index.is_unique
        or not t.index.equals(m.index)
        or not x.index.equals(c.index)
        or len(m) != sum(v[2] for v in GROUPS.values())
        or not np.isfinite(slope).all()
    ):
        raise ValueError("Cohort changed")
    np.testing.assert_array_equal(x.to_numpy(), t[x.columns].to_numpy())
    np.testing.assert_allclose(
        c[m.columns].values.astype(float), m.values.astype(float), equal_nan=True
    )
    y = -np.asarray(slope, float)
    raw = x.loc[:, genes].to_numpy(float)
    ranked = rankdata(raw, axis=1, method="average") / len(genes)
    weights = np.stack(list(directions.values())).T
    risk = ranked @ weights
    idx = groups(c)[FIRST]
    current = score.decline(risk[idx], c.iloc[idx], y[idx], directions)
    earlier = read(fd.OUT / "decline.csv")
    pd.testing.assert_frame_equal(
        current, earlier, atol=1.0e-9, rtol=1.0e-10, check_exact=False
    )
    return x, c, y, directions, raw, ranked, risk


def groups(c):
    ids = {}
    for name, (current, disease, n) in GROUPS.items():
        ix = np.flatnonzero(c.current.eq(current) & c.copd.eq(disease))
        if len(ix) != n:
            raise ValueError("Changed cohort size")
        ids[name] = ix
    np.testing.assert_array_equal(
        np.sort(np.concatenate(list(ids.values()))), np.arange(len(c))
    )
    return ids


def compare_scales(x, c, y, risk, raw, axes):
    """Check where the earlier analysis differs from the new one."""
    table = fd.a.read("symbols.csv")
    archive = read(fd.a.OUT / "decline.csv")
    bank = fd.ad.read()
    out = []
    for name in (fd.BOTH, fd.FORMER, fd.CURRENT):
        key = (name, fd.MODEL, "all")
        for panel, genes in [
            (fd.a.PANEL, table.loc[table.primary, "gene"]),
            (fd.a.LARGE, table.gene),
            ("shared_inhalers", None),
        ]:
            if genes is not None:
                vector = -fd.ad.decode(bank, *key[1:], genes, name, exclude=fd.AIR)
                data = x.loc[:, genes].to_numpy(float)
                s = data @ vector
                r = (rankdata(data, axis=1, method="average") / len(genes)) @ vector
            else:
                s = raw @ axes[key]
                r = risk[:, list(axes).index(key)]
                data = raw
            for scale, v in [("supplied", s), ("rank", r)]:
                for group in ("copd", FIRST):
                    ix = (
                        np.flatnonzero(c.copd.eq(1))
                        if group == "copd"
                        else groups(c)[FIRST]
                    )
                    covar = c.iloc[ix].copy()
                    if group == FIRST:
                        # Drop the smoking indicator, which is constant in this subset.
                        row = score.decline(
                            v[ix, None], covar, y[ix], {key: axes[key]}
                        ).iloc[0]
                        slope, lo, hi = (
                            row.loss_ml_per_year_per_sd,
                            row.lower,
                            row.upper,
                        )
                    else:
                        q = response.regression(v[ix], covar, y[ix], False)
                        slope, lo, hi = q["slope"], q["low"], q["high"]
                        if scale == "supplied" and genes is not None:
                            ref = archive[
                                (archive.method == fd.MODEL)
                                & archive["size"].eq("all")
                                & archive.smoking.eq(name)
                                & archive.panel.eq(panel)
                                & archive["sample"].eq("copd")
                            ]
                            np.testing.assert_allclose(
                                ref[["slope", "low", "high"]].to_numpy(),
                                [[slope, lo, hi]],
                                atol=1.0e-8,
                                rtol=1.0e-10,
                            )
                    out.append(
                        {
                            "training": name,
                            "panel": panel,
                            "genes": data.shape[1],
                            "scaling": scale,
                            "group": group,
                            "n": len(ix),
                            "slope": slope,
                            "lower": lo,
                            "upper": hi,
                        }
                    )
    return pd.DataFrame(out)


def assessments(x, extended, scores, axes, y):
    j = list(axes).index(PRIMARY)
    risk = scores[:, j]
    np.column_stack([x, risk])
    ref = fc.leaveout(x) @ y
    out = []

    def record(pred, method, base=ref):
        out.append(fc.record(pred, y, base, method=method))

    record(ref, fc.CLIN)
    record((y.sum() - y) / (len(y) - 1), "mean")
    record(fc.leaveout(x[:, [-1]]) @ y, "fev1")
    record(fc.leaveout(risk[:, None]) @ y, "score_only")
    for i, key in enumerate(axes):
        name = MAIN if key == PRIMARY else "+".join(key)
        record(fc.leaveout(np.column_stack([x, scores[:, i]])) @ y, name)
    for label, fun, u in [
        (fc.MORE, lambda t: fc.leaveout(t) @ y, extended),
        (fc.RIDGE, lambda t: fc.leaveout(t, 10.0) @ y, x),
        (fc.FOREST, lambda t: fc.forest(t, y), x),
    ]:
        base = fun(u)
        record(base, label)
        record(fun(np.column_stack([u, risk])), label + "+model", base)
    df = pd.DataFrame(out)
    df["reference"] = df.method.map(
        {k + "+model": k for k in (fc.MORE, fc.FOREST, fc.RIDGE)}
    ).fillna(fc.CLIN)
    return df


def other_groups(x, z, y, ids):
    out = []
    for a, b in [*((k, k) for k in GROUPS), (FIRST, SECOND), (SECOND, FIRST)]:
        ix = ids[a]
        test = ids[b]

        def predict(t, a=a, b=b, ix=ix, test=test):
            if a == b:
                return fc.leaveout(t[ix]) @ y[ix]
            return fc.smoother(t, ix, test) @ y[ix]

        base = predict(x)
        for label, pred in [(fc.CLIN, base), (MAIN, predict(z))]:
            out.append(fc.record(pred, y[test], base, fit=a, test=b, method=label))
    return pd.DataFrame(out)


def review(accuracies, drop):
    a = accuracies.set_index("method", verify_integrity=True)
    primary = a.loc[MAIN]
    if (
        not a.n.eq(33).all()
        or not np.isfinite(a[["mse", "mae", "gain", "absolute_gain"]]).all().all()
        or len(drop) != 1
        or drop.removals.item() != 33
    ):
        raise ValueError("Invalid forecast comparisons")

    def better(m):
        v = a.loc[m]
        return primary.mse < v.mse and primary.mae < v.mae

    comparisons = [f"{fd.FORMER}+{b}+all" for b in fc.BASES]
    notes = {
        "beats_clinical": better(fc.CLIN),
        "all_omissions": drop.minimum.item() > 0,
        "ridge": a.loc[fc.RIDGE + "+model"].mse < a.loc[fc.RIDGE].mse,
        "extended": a.loc[fc.MORE + "+model"].mse < a.loc[fc.MORE].mse,
        "beats_measured": all(better(k) for k in comparisons),
        "beats_forest": primary.mse < a.loc[fc.FOREST].mse,
    }
    return pd.DataFrame(
        [
            dict(
                **notes,
                check_elsewhere=all(list(notes.values())[:4]),
                prefer_particle=all(notes.values()),
            )
        ]
    )


def run(src, disarm, check):
    x, c, loss, axes, raw, ranks, risk = inputs(src, disarm)
    ids = groups(c)
    ix = ids[FIRST]
    full = c[fc.BASIC].to_numpy(float)
    x0 = full[ix]
    ext = c[fc.BASIC + fc.EXTRA].to_numpy(float)[ix]
    y = loss[ix]
    key = axes[PRIMARY]
    z = risk[:, list(axes).index(PRIMARY)]
    if np.isnan(x0).any():
        raise ValueError("Incomplete former smoker design")
    allz = np.column_stack([full, z])
    z0 = allz[ix]
    print("Rechecking previous panels", flush=True)
    scales = compare_scales(x, c, loss, risk, raw, axes)
    compare = other_groups(full, allz, loss, ids)
    print("Testing forecasts and omissions", flush=True)
    accuracies = assessments(x0, ext, risk[ix], axes, y)
    drop = pd.DataFrame([fc.omit(x0, z0, y)])
    curve = fc.sizes(x0, z0, y)
    tests = fc.nulls(x0, z[ix], y, ranks[ix], key)
    sensitive = pd.DataFrame([fc.stability(x0, z[ix], raw[ix] @ key, y)])
    result = review(accuracies, drop)
    for k, t in {
        "scales": scales,
        "transfer": compare,
        "forecasts": accuracies,
        "omissions": drop,
        "curves": curve,
        "randomized": tests,
        "robustness": sensitive,
        "forecast_decision": result,
    }.items():
        fd.save(k, t, check)
    print(result.to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("src", type=Path)
    cli.add_argument("disarm", type=Path)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    run(a.src, a.disarm, a.check)
