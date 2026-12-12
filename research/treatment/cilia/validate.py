"""Compare trained, measured and marker directions on whole donors and external cohorts."""

import argparse
import csv
import gzip
import hashlib
import io
import re
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from paired_model import HERE, SIZES, SUBJECTS, paired, save, split
from panel import GENES

SEED = 12062026
ACCESSIONS = {
    "GSE5264_series_matrix.txt.gz": "eb80290c2a9810dbb5958acd8b1f6f065b4b970a022c5a5d3c59dbfdf8ec4c11",
    "GPL570.annot.gz": "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394",
}
CLASSIFIERS = {"foxj1", "ridge"}


def course(folder):
    def load(filename):
        b = (folder / filename).read_bytes()
        assert hashlib.sha256(b).hexdigest() == ACCESSIONS[filename]
        return gzip.decompress(b).decode("latin1")

    text = load("GSE5264_series_matrix.txt.gz")
    header, body = text.split("!series_matrix_table_begin")

    def field(prefix):
        line = next(
            t for t in header.splitlines() if t.startswith("!Sample_" + prefix + "\t")
        )
        return next(csv.reader([line], delimiter="\t"))[1:]

    probes = pd.read_csv(
        io.StringIO(body.strip().split("!series_matrix_table_end")[0]),
        sep="\t",
        index_col=0,
    )
    assert probes.columns.to_list() == field("geo_accession") and set(
        field("platform_id")
    ) == {"GPL570"}
    assert (
        probes.shape == (54675, 30)
        and probes.min().min() > 0
        and np.isfinite(probes.values).all()
    )
    labels = []
    for label in field("title"):
        match = re.fullmatch(
            r"Bronchial epithelial cells, day (\d+), donor (\d+)", label
        )
        day, number = map(int, match.groups())
        labels.append((number, day))
    mapping = (
        load("GPL570.annot.gz")
        .split("!platform_table_begin")[1]
        .split("!platform_table_end")[0]
    )
    table = {}
    for row in mapping.strip().splitlines()[1:]:
        pid, _, symbol, *_ = row.split("\t", 3)
        choices = {
            s.strip() for s in symbol.split("///") if s.strip() not in ("", "---")
        }
        if len(choices) == 1:
            table[pid] = next(iter(choices))
    frame = np.log2(probes).groupby(pd.Series(table)).mean().T
    frame.index = pd.MultiIndex.from_tuples(labels, names=["donor", "day"])
    assert frame.index.is_unique and len(frame.columns) > 15000
    return frame.sort_index()


def norm(a):
    return np.linalg.norm(a, axis=-1)


def unit(x):
    n = norm(x)
    return x / n if n > 0 else np.zeros_like(x)


def agreement(reference, delta):
    u = unit(reference)
    dot = float(u @ delta)
    return dot, float(u @ unit(delta)), float((dot > 0) + 0.5 * (dot == 0))


def average_by_fold(axes, limit):
    keys = [f"pair{i}_size{limit}_" for i in range(4)]
    methods = [s[len(keys[0]) :] for s in axes if s.startswith(keys[0])]
    return pd.DataFrame({m: axes[[k + m for k in keys]].mean(1) for m in methods})


def base_row(study, subject, cohort, method, size, n, reference, delta, history):
    dot, cosine, direction = agreement(reference, delta)
    return {
        "study": study,
        "donor": subject,
        "cohort": cohort,
        "smoking": history,
        "method": method,
        "limit": size,
        "n_fit": n,
        "genes": len(reference),
        "difference": dot,
        "cosine": cosine,
        "direction": direction,
    }


def held(x, axes):
    n = len(SUBJECTS)
    assert x.columns.to_list() == axes.index.to_list()
    d = x.to_numpy()[n:] - x.to_numpy()[:n]
    for size in SIZES:
        for f in range(4):
            train, test = split(f, size)
            prefix = f"pair{f}_size{size}_"
            for field in axes:
                if not field.startswith(prefix):
                    continue
                method = field[len(prefix) :]
                reference = axes[field].values
                if method == "direct":
                    np.testing.assert_allclose(reference, d[train].mean(0), atol=1e-10)
                for i in test:
                    label = "COPD" if SUBJECTS[i][0] == "C" else "Control"
                    r = base_row(
                        "differentiation",
                        SUBJECTS[i],
                        label,
                        method,
                        size,
                        len(train),
                        reference,
                        d[i],
                        "reported history" if label == "COPD" else "no",
                    )
                    r["fold"] = f
                    if method not in CLASSIFIERS:
                        r["mse"] = np.square(d[i] - reference).mean()
                    yield r


def trajectories(x, axes):
    days = []
    rows = []
    shared = x.columns.intersection(axes.index)
    for size in SIZES:
        refs = average_by_fold(axes, size).loc[shared]
        for donor, table in x[shared].groupby(level=0):
            block = table.droplevel(0)
            assert block.index.is_monotonic_increasing and {0, 28} <= set(block.index)
            delta = (block - block.loc[0]).values
            for method, reference in refs.items():
                r = base_row(
                    "time",
                    donor,
                    "Control",
                    method,
                    size,
                    np.nan,
                    reference.to_numpy(),
                    delta[-1],
                    "no",
                )
                trajectory = delta @ unit(reference.to_numpy())
                contrasts = np.array([b - a for a, b in combinations(trajectory, 2)])
                r["time_pairs"] = len(contrasts)
                r["ordered"] = np.mean((contrasts > 0) + 0.5 * (contrasts == 0))
                r["rho"] = (
                    spearmanr(block.index, trajectory).statistic
                    if np.ptp(trajectory) > 0
                    else np.nan
                )
                rows.append(r)
                for day, number in zip(block.index, trajectory, strict=True):
                    days.append((size, donor, day, method, number))
    return rows, pd.DataFrame(
        days, columns=["limit", "donor", "day", "method", "score"]
    )


def atlas(folder, axes, source="atlas"):
    c = pd.read_csv(folder / f"{source}_subjects.csv")
    x = pd.read_csv(folder / f"{source}_scores.csv.gz", index_col="gene")
    shared = x.index.intersection(axes.index)
    assert len(shared) > 10000 and x.index.is_unique
    for size in SIZES:
        refs = average_by_fold(axes, size).loc[shared]
        for subject in c[c.primary].itertuples():
            for group in ["Basal", "Club"]:
                if group == "Club" and getattr(subject, "Club", 0) < 5:
                    continue
                d = (
                    x.loc[shared, f"{subject.donor}_Ciliated"]
                    - x.loc[shared, f"{subject.donor}_{group}"]
                )
                for method, reference in refs.items():
                    r = base_row(
                        ("cilia_vs_" if source == "atlas" else "distal_vs_") + group,
                        subject.donor,
                        subject.group,
                        method,
                        size,
                        np.nan,
                        reference.to_numpy(),
                        d.to_numpy(),
                        subject.smoking_history,
                    )
                    r["count1"] = subject.Ciliated
                    r["count0"] = getattr(subject, group)
                    r["basal_count"] = subject.Basal
                    yield r


def targets(folder):
    c = pd.read_csv(folder / "atlas_subjects.csv")
    t = pd.read_csv(folder / "atlas_scores.csv.gz", index_col="gene")
    rows = []
    for subject in c[c.primary].itertuples():
        for subtype in ["Basal", "Ciliated", "Club"]:
            count = getattr(subject, subtype)
            if count >= 5:
                for gene in GENES:
                    value = t[f"{subject.donor}_{subtype}"].get(gene, np.nan)
                    rows.append(
                        (
                            subject.donor,
                            subject.group,
                            subject.smoking_history,
                            subtype,
                            count,
                            gene,
                            value,
                            np.expm1(value),
                        )
                    )
    return pd.DataFrame(
        rows,
        columns=[
            "donor",
            "group",
            "smoking",
            "subtype",
            "cells",
            "gene",
            "logcp10k",
            "cp10k",
        ],
    )


def bootstrap(s):
    if len(s) == 0:
        return (np.nan, np.nan)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(len(s), size=(10000, len(s)))
    return np.quantile(np.asarray(s)[draws].mean(1), [0.025, 0.975])


def slices(z):
    yield "all", z
    if z.study.iloc[0] == "time":
        return
    yield from z.groupby("cohort")
    if z.study.iloc[0].startswith("distal_vs"):
        yield "twenty_cells", z[z[["count1", "count0"]].min(1) >= 20]
    if z.study.iloc[0].startswith("cilia_vs"):
        yield "COPD_recorded_smoke", z[z.cohort.eq("COPD") & z.smoking.eq("yes")]
        yield "ten_cells", z[z[["count1", "count0", "basal_count"]].min(1) >= 10]


def summarize(t):
    for (study, limit), g in t.groupby(["study", "limit"]):
        for sub, b in slices(g):
            ref = b[b.method.eq("direct")].set_index("donor").sort_index()
            assert ref.index.is_unique
            for method, q in b.groupby("method"):
                z = q.set_index("donor").sort_index()
                assert z.index.equals(ref.index)
                row = {
                    "study": study,
                    "limit": limit,
                    "subset": sub,
                    "method": method,
                    "n": len(z),
                    "genes": int(z.genes.iloc[0]),
                    "direction": z.direction.mean(),
                    "positive": (z.direction == 1.0).sum(),
                    "mse": z.mse.mean(),
                    "cosine": z.cosine.mean(),
                    "delta_cos": (z.cosine - ref.cosine).mean(),
                    "rho": z.rho.mean(),
                    "ordered": z.ordered.mean(),
                }
                row["cos_low"], row["cos_high"] = bootstrap(z.cosine - ref.cosine)
                row["mse_low"], row["mse_high"] = bootstrap((ref.mse - z.mse).dropna())
                yield row


def assess(folder, write):
    axes = pd.read_csv(HERE / "axes.csv.gz", index_col="gene")
    train = paired(folder)
    val = folder / "cilia"
    timeline, days = trajectories(course(val), axes)
    results = pd.DataFrame(
        [*held(train, axes), *timeline, *atlas(val, axes), *atlas(val, axes, "rustam")]
    )
    summary = pd.DataFrame(summarize(results))
    save("target_counts.csv", targets(val), write)
    save("atlas_subjects.csv", pd.read_csv(val / "atlas_subjects.csv"), write)
    save("validation.csv", results, write)
    save("time.csv", days, write)
    save("summary.csv", summary, write)
    z = summary[(summary["limit"] == 12) & (summary.subset == "all")]
    print(
        z[
            [
                "study",
                "method",
                "n",
                "positive",
                "mse",
                "cosine",
                "delta_cos",
                "cos_low",
                "cos_high",
                "ordered",
                "rho",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    assess(args.folder, args.write)
