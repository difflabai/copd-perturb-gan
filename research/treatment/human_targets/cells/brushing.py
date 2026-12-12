"""Check the four fixed genes on smoking-stratified brushings, progression and biopsies."""

import argparse
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cilia"))
import transfer as tests
from v17 import configuration

STABLE = ("ALDH2", "MAPKAPK5", "RARB", "TGFB2")
METHODS = ("separate", "conditional", "direct", "empirical")
PRIMARY = "Basal_separate"
REFERENCES = [*tests.CLINICAL, "Basal_direct", "Basal_empirical", "ALDH2"]


def axes():
    calls = pd.read_csv(HERE / "by_gene.csv")
    axes = pd.DataFrame(index=pd.Index(STABLE, name="gene"))
    for cell in ("Basal", "AT2"):
        folds = calls[(calls.cell == cell) & calls.stable & (calls.group == "held")]
        assert (
            len(folds) == (16 if cell == "Basal" else 12)
            and not folds.duplicated(["gene", "fold"]).any()
        )
        for method in METHODS:
            axes[cell + "_" + method] = folds.groupby("gene")[method].mean()
    axes["ALDH2"] = (axes.index == "ALDH2").astype(float)
    assert np.isfinite(axes.values).all() and (np.linalg.norm(axes, axis=0) > 0).all()
    return axes


def covariate(c):
    z = c[["age", "male", "current", "pack_years", "asthma"]].copy()
    z["missing"] = z.pack_years.isna().astype(int)
    z.pack_years = z.pack_years.fillna(z.pack_years.median())
    design = np.c_[np.ones(len(c)), c.copd, z]
    assert np.isfinite(design).all()
    return design


def measured(c, x, w):
    assert x.index.equals(c.index) and w.index.isin(x.columns).all()
    rng = np.random.default_rng(20261212)
    rows = []
    for stratum in ("former", "current", "combined"):
        take = (
            np.ones(len(c), dtype=bool)
            if stratum == "combined"
            else c.current.eq(float(stratum == "current")).values
        )
        y = c.copd[take].to_numpy(int)
        m = x.loc[take, w.index].values
        a, b = [m[y == i] for i in (0, 1)]
        delta = b.mean(0) - a.mean(0)
        counts = np.zeros((5000, len(w)))
        for k in (0, 1):
            for smoke in (0, 1):
                ix = (y == k) & (c.current[take].to_numpy() == smoke)
                if not ix.any():
                    continue
                v = m[ix]
                counts += (
                    (2 * k - 1)
                    * v[rng.integers(len(v), size=(5000, len(v)))].sum(1)
                    / (y == k).sum()
                )
        lo, hi = np.quantile(counts, [0.025, 0.975], axis=0)
        design = covariate(c.loc[take])
        if stratum != "combined":
            design = np.delete(design, 4, axis=1)
        # Require the case indicator to be estimable even if a nuisance column vanishes.
        assert np.linalg.matrix_rank(design) > np.linalg.matrix_rank(
            np.delete(design, 1, axis=1)
        )
        adj = np.linalg.lstsq(design, m, rcond=None)[0][1]
        for i, g in enumerate(w.index):
            rows.append(
                {
                    "group": stratum,
                    "gene": g,
                    "n_copd": len(b),
                    "n_control": len(a),
                    "delta": delta[i],
                    "low": lo[i],
                    "high": hi[i],
                    "adjusted": adj[i],
                }
            )
    out = pd.DataFrame(rows)
    signs = []
    for g, t in out.groupby("group"):
        effect = t.set_index("gene").delta.reindex(w.index)
        for name in w:
            if name == "ALDH2":
                continue
            hit = effect * w[name]
            signs.append(
                {
                    "group": g,
                    "model": name,
                    "correct": (hit > 0).sum(),
                    "opposite": (hit < 0).sum(),
                    "zero": (hit == 0).sum(),
                }
            )
    return out, pd.DataFrame(signs)


@contextmanager
def comparisons(models):
    saved = tests.MODELS, tests.REFERENCES
    try:
        tests.MODELS, tests.REFERENCES = list(models), list(REFERENCES)
        yield
    finally:
        tests.MODELS, tests.REFERENCES = saved


def progression(folder, w):
    x, c, y, _, _ = tests.participants.load(folder)
    observed, signs = measured(c, x, w)
    scores = x.loc[:, w.index].values @ (w.to_numpy() / np.linalg.norm(w, axis=0))
    data = {name: scores[:, [i]] for i, name in enumerate(w)}
    with comparisons(list(w)):
        estimates, fits = tests.run_folds(data, c, y)
        summary, diffs = tests.summarize(c, y, estimates, fits)
        biopsy = tests.interventions(folder, w)
    return {
        "brushing": observed,
        "direction": signs,
        "clinical_error": summary,
        "clinical_difference": diffs,
        "slopes": fits,
        "biopsies": biopsy,
    }


def decision(r):
    d = r["brushing"]
    a = d[(d.gene == "ALDH2") & (d.group != "combined")]
    assert len(a) == 2
    combined = d[(d.gene == "ALDH2") & (d.group == "combined")]
    support = (
        (a.high < 0).all() and (a.adjusted < 0).all() and combined.adjusted.item() < 0
    )
    s = (
        r["direction"]
        .pivot(index="group", columns="model", values="correct")
        .loc[["former", "current"]]
    )
    edge = (s[PRIMARY] > s[["Basal_direct", "Basal_empirical"]].max(axis=1)).all()
    diff = r["clinical_difference"]
    q = diff[
        (diff.group == "copd") & (diff.fraction == 1) & (diff.model == PRIMARY)
    ].set_index("reference")
    assert len(q) == len(REFERENCES)
    baseline = q.loc[tests.CLINICAL]
    win = ((baseline.gain >= 0.05) & (baseline.low > 0)).all()
    better = (q.gain > 0).all()
    f = r["slopes"]
    raw = f.loc[(f.fraction == 1) & (f.model == PRIMARY), "slope_per_sd"]
    assert len(raw) == 50
    stable = (raw < 0).mean() >= 0.8
    return pd.DataFrame(
        [
            {
                "lower_ALDH2": support,
                "signs": edge,
                "clinical": win,
                "other": better,
                "negative_fits": int((raw < 0).sum()),
                "stable": stable,
                "passes": edge and win and better and stable,
            }
        ]
    )


def run(folder, write):
    configuration()
    w = axes()
    results = progression(folder, w)
    results["progression"] = decision(results)
    results["weights"] = w.reset_index()
    for key, table in results.items():
        p = HERE / (key + ".csv")
        text = table.to_csv(index=False, float_format="%.12g")
        if write:
            p.write_text(text)
        assert p.read_text() == text
    print(results["progression"].to_string(index=False))
    print(results["brushing"].query("gene=='ALDH2'").round(4).to_string(index=False))
    print(
        results["clinical_error"]
        .query("group=='copd' and fraction==1")
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    run(a.data, a.write)
