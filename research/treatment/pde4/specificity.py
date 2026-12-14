"""Post hoc trial checks. Keep all 130 fixed directions in each multiple-search calculation."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from axes import (
    CHEM,
    COMBO,
    CONSENSUS,
    GADD,
    MODEL,
    NORM_EPS,
    OBSERVED,
    RADD,
    freeze,
    unit,
)
from participant import credits, load, strict
from visits import DOSES, HERE, samples, save

LABA = ("Salmeterol", "Indacaterol 2h")
PANEL = (*LABA, MODEL, OBSERVED, CHEM, RADD, GADD, CONSENSUS, COMBO)


def simultaneous(x):
    """Exact same-person sign flips within one dose. Include correlations between directions."""
    votes = 2 * credits(x) - 1
    n = len(x)
    if not 0 < n <= 18:
        raise ValueError("Size")
    obs = np.abs(votes.sum(0))
    hist = np.zeros(n + 1, dtype=np.int64)
    for i in range(0, 2**n, 4096):
        k = np.arange(i, min(i + 4096, 2**n))[:, None]
        signs = 1.0 - 2.0 * ((k >> np.arange(n)) % 2)
        extreme = np.max(abs(signs @ votes), axis=1)
        hist += np.bincount(extreme.astype(int), minlength=n + 1)
    if hist.sum() != 2**n:
        raise ValueError("Missing permutations")
    p = np.cumsum(hist[::-1])[::-1][obs.astype(int)] / hist.sum()
    return pd.DataFrame(
        {
            "rule": x.columns,
            "n": n,
            "positive": (votes > 0).sum(0),
            "ties": (votes == 0).sum(0),
            "assignments": hist.sum(),
            "max_sign_p": p,
            "both_doses_bound": np.minimum(1.0, 2 * p),
        }
    )


def disjoint(s, people, score):
    out = []
    for name, co in [
        ("strict", s[s.strict]),
        ("other", s[~s.strict]),
        ("neither strict group", s[~s.index.isin(people)]),
    ]:
        if name == "neither strict group" and len(set(co.index) & people):
            raise ValueError("Overlap")
        z = score.loc[co.a].values - score.loc[co.b].values
        out.append(
            pd.DataFrame(
                {
                    "rule": score.columns,
                    "cohort": name,
                    "n": len(co),
                    "positive": (z > NORM_EPS).sum(0),
                    "ties": (abs(z) <= NORM_EPS).sum(0),
                }
            )
        )
    return pd.concat(out, ignore_index=True)


def residuals(x, w):
    shared = w[list(LABA)].to_numpy()
    if np.linalg.matrix_rank(shared) != 2 or not x.columns.equals(w.index):
        raise ValueError("Reference")
    basis, _ = np.linalg.qr(shared)
    x0 = x.to_numpy()
    out = []
    leading = []
    for name in w:
        a = w[name].to_numpy()
        if abs(a.sum()) > 1e-9 or abs(a @ a - 1) > 1e-9:
            raise ValueError("Nonstandard reference")
        along = basis @ (basis.T @ a)
        left = a - along
        if np.max(abs(basis.T @ left)) > 1e-8:
            raise ValueError("Residual")
        products = (x0.mean(0) - x0.mean()) * a
        ids = np.argsort(-abs(products), kind="stable")
        frac = along @ along
        for k in (0, 1, 5, 20):
            kept = ids[k:]
            b = unit(w[name].iloc[kept])
            v = x0[:, kept] @ b.to_numpy()
            out.append(
                {
                    "rule": name,
                    "n": len(x),
                    "remove": k,
                    "combination_cosine": shared[:, 0] @ shared[:, 1],
                    "weight_in_span": frac,
                    "positive": (v > NORM_EPS).sum(),
                    "mean": v.mean(),
                    "after_span_positive": (x0 @ left > NORM_EPS).sum()
                    if k == 0 and 1 - frac > 1e-10
                    else None,
                }
            )
        if name in LABA:
            for i, q in enumerate(ids[:20]):
                leading.append(
                    {
                        "rule": name,
                        "rank": i + 1,
                        "symbol": w.index[q],
                        "weight": a[q],
                        "mean_change": x0[:, q].mean(),
                        "centered_contribution": products[q],
                    }
                )
    return pd.DataFrame(out), pd.DataFrame(leading)


def run(data, write):
    w, _, _, genes = freeze()
    safe, y = load(data, w.index)
    source = pd.read_csv(HERE / "paired_rna.csv")
    groups = {dose: samples(safe, "Sputum", dose) for dose in DOSES}
    people = set.union(*(set(g.index[g.strict]) for g in groups.values()))
    post = y @ w[list(PANEL)]
    tables = {}
    for dose, g in groups.items():
        x = strict(y, g)
        all_signs = simultaneous(x @ w)
        ref = source.loc[(source.dose == dose) & (source.tissue == "Sputum")].set_index(
            "rule"
        )
        np.testing.assert_array_equal(
            all_signs.positive, ref.loc[all_signs.rule, "positive"]
        )
        if (
            len(all_signs) != 130
            or (
                all_signs.max_sign_p + 1e-12
                < ref.loc[all_signs.rule, "sign_p"].fillna(0).values
            ).any()
        ):
            raise ValueError("Original audit")
        post_split = disjoint(g, people, post)
        weights, contrib = residuals(x[genes], w.loc[genes, list(PANEL)])
        for name, tab in [
            ("simultaneous", all_signs),
            ("post_cases", post_split),
            ("shared", weights),
            ("leading", contrib),
        ]:
            tables.setdefault(name, []).append(tab.assign(dose=dose))
        print(
            dose,
            len(x),
            "directions",
            len(all_signs),
            "minimum corrected",
            all_signs.max_sign_p.min(),
        )
    for k, t in tables.items():
        save(k + ".csv", pd.concat(t, ignore_index=True), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.data, a.write)
