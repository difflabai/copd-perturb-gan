"""Evaluate the fixed short or long predictions against separate biopsy studies."""

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from sources import HERE, comparisons, culture, describe

sys.path.insert(0, str(HERE.parent))
from generate import batches, snapshot
from score import decode, decoder
from targets import references

BOOT = 5000
TARGET = "budesonide"
ROLES = ["predicted", "direct", "reversal"]
DIRECT = "cultured_HBE"


@torch.inference_mode()
def directions(folder, cap):
    torch.set_num_threads(1)
    sd = snapshot()
    net = decoder(sd)
    root = HERE.parent
    out = root if cap == 320 else root / "length"
    vectors = []
    for filename, cfg, _, baseline in batches(root, sd, cap=cap):
        batch = json.loads((out / "draws" / filename).read_text())
        assert cfg == batch["config"]
        scores = {}
        for key, row in zip(cfg["keys"], batch["rows"], strict=True):
            x, _, n = decode(row, baseline, net)
            assert n > 0
            scores[key] = x
        offset = (scores.pop("blank1") + scores.pop("blank2")) / 2
        assert len(scores) == 6 and all(x.endswith("@1") for x in scores)
        vectors.append(
            pd.DataFrame(
                {name[:-2]: v - offset for name, v in scores.items()},
                index=baseline.index,
            )
        )
    assert len(vectors) == 9 and all(v.index.equals(vectors[0].index) for v in vectors)
    predicted = sum(vectors) / len(vectors)
    assert TARGET in predicted and predicted.index.is_unique
    refs, _ = references()
    current = pd.read_csv(root / "current_v17/directions.csv", index_col="gene")
    refs["v17_current"] = current.filter(regex=r"-(22|251)$").mean(axis=1)
    refs["empirical"] = current.filter(regex=r"-empirical$").mean(axis=1)
    w = predicted.copy()
    w[DIRECT] = culture(folder)
    for key, vec in refs.items():
        w[key] = -vec
    roles = pd.Series(
        ["predicted"] * len(predicted.columns) + ["direct"] + ["reversal"] * len(refs),
        index=w.columns,
    )
    return w.fillna(0), roles


def samples(meta):
    """One weight per person, keeping original group sizes through stratified resampling."""
    rng = np.random.default_rng(20261212)
    w = np.zeros((1 + BOOT, len(meta)))
    for arm, group in meta.groupby("arm"):
        n = len(group)
        sign = -1 if arm == 0 else 1
        den = int((meta.arm.eq(0) if arm == 0 else meta.arm.ne(0)).sum())
        w[0, group.index] = sign / den
        w[1:, group.index] = (
            sign * rng.multinomial(n, np.repeat(1 / n, n), size=BOOT) / den
        )
    np.testing.assert_allclose(w[:, meta.arm.ne(0)].sum(axis=1), 1)
    if meta.arm.eq(0).any():
        np.testing.assert_allclose(w[:, meta.arm.eq(0)].sum(axis=1), -1)
    return w


def align(w, x, refs):
    """Compute many cosine similarities without allocating bootstrap-by-gene matrices."""
    scaled = refs / np.linalg.norm(refs, axis=0)
    dot = x @ scaled
    gram = x @ x.T
    mag = np.sqrt(((w @ gram) * w).sum(axis=1))
    assert np.isfinite(dot).all() and np.all(mag > 1e-10)
    result = (w @ dot) / mag[:, None]
    assert np.max(np.abs(result)) <= 1 + 1e-9
    return result


def interval(v):
    return np.percentile(v[1:], [2.5, 97.5]).tolist()


def check(key, meta, measured, ref, roles):
    assert len(meta) == len(measured) and np.array_equal(
        meta.index, np.arange(len(meta))
    )
    common = ref.index.intersection(measured.columns)
    x = measured.loc[:, common].to_numpy()
    vectors = ref.loc[common].to_numpy()
    assert len(common) > 5000 and np.all(np.isfinite(x))
    weights = samples(meta)
    y = align(weights, x, vectors)
    flips = None
    if key == "budesonide_6h":
        signs = np.array(list(itertools.product((-1, 1), repeat=len(meta)))) / len(meta)
        flips = align(signs, x, vectors)
        np.testing.assert_allclose(flips[-1], y[0])
    result = []
    drugs = roles.eq("predicted").to_numpy()
    for j, label in enumerate(ref.columns):
        low, high = interval(y[:, j])
        p = np.mean(flips[:, j] >= y[0, j] - 1e-12) if flips is not None else np.nan
        result.append(
            {
                "comparison": key,
                "reference": label,
                "type": roles.loc[label],
                "common_genes": len(common),
                "nonzero": np.count_nonzero(vectors[:, j]),
                "similarity": y[0, j],
                "lower": low,
                "upper": high,
                "paired_p_greater": p,
                "rank_among_six": 1 + (y[0, drugs] > y[0, j]).sum()
                if drugs[j]
                else np.nan,
            }
        )
    target = ref.columns.get_loc(TARGET)
    decoys = drugs & (ref.columns != TARGET)
    rows = []
    for other in ("strongest_decoy", DIRECT):

        def diff(vals, other=other):
            comparator = (
                vals[:, decoys].max(axis=1)
                if other == "strongest_decoy"
                else vals[:, ref.columns.get_loc(DIRECT)]
            )
            return vals[:, target] - comparator

        v = diff(y)
        lo, hi = interval(v)
        p = np.mean(diff(flips) >= v[0] - 1e-12) if flips is not None else np.nan
        rows.append(
            {
                "comparison": key,
                "benchmark": other,
                "name": ref.columns[decoys][np.argmax(y[0, decoys])]
                if other == "strongest_decoy"
                else other,
                "bud_minus_benchmark": v[0],
                "lower": lo,
                "upper": hi,
                "paired_p_greater": p,
            }
        )
    return result, rows


def tables(folder, cap, subset):
    ref, roles = directions(folder, cap)
    rows = []
    grouping = []
    diffs = []
    for study in subset:
        for key, meta, x in comparisons(folder, study):
            grouping.extend(describe(key, meta))
            cur, d = check(key, meta, x, ref, roles)
            rows.extend(cur)
            diffs.extend(d)
            print(
                key,
                [
                    (r["reference"], round(r["similarity"], 4), r["rank_among_six"])
                    for r in cur
                    if r["reference"] in {TARGET, DIRECT} or r["rank_among_six"] == 1
                ],
                flush=True,
            )
    return {
        "counts": pd.DataFrame(grouping),
        "similarity": pd.DataFrame(rows),
        "advantage": pd.DataFrame(diffs),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--long", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument(
        "--copd-only",
        action="store_true",
        help="Development check. Does not release partial tables.",
    )
    a = ap.parse_args()
    if a.write and a.copd_only:
        raise ValueError("Both studies are required")
    bundle = tables(
        a.folder,
        8192 if a.long else 320,
        ["copd"] if a.copd_only else ["acute", "copd"],
    )
    if not a.copd_only:
        for name, data in bundle.items():
            dest = HERE / (("long_" if a.long else "") + name + ".csv")
            if a.write:
                data.to_csv(dest, index=False, float_format="%.10g")
            else:
                pd.testing.assert_frame_equal(
                    data, pd.read_csv(dest), check_dtype=False, atol=1e-7, rtol=1e-6
                )
