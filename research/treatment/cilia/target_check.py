"""Donor-level checks of a cell-state choice. See DEPTH.md."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from paired_model import HERE, SUBJECTS, paired, save
from panel import GENES
from validate import bootstrap, course

MAIN = "EPHX2"


def detection(n, k, depth):
    """Probability of >=1 success with simple sampling without replacement."""
    n, k, depth = np.broadcast_arrays(n, k, depth)
    assert all(np.equal(a, np.round(a)).all() for a in (n, k, depth))
    assert ((0 <= k) & (k <= n) & (depth >= 0) & (depth <= n) & (n > 0)).all()
    prob = hypergeom.sf(0, n, k, depth)
    assert np.all(np.isfinite(prob))
    return prob


def one_study(folder, study):
    s = pd.read_csv(folder / f"{study}_subjects.csv")
    g = pd.read_csv(folder / f"{study}_counts.csv.gz", index_col="gene")
    p = pd.read_csv(folder / f"{study}_positive.csv", index_col="gene")
    t = pd.read_csv(folder / f"{study}_depths.csv", index_col="group").total
    assert g.index.is_unique and p.index.tolist() == GENES and t.index.is_unique
    assert (g.sum() <= t).all() and (g.loc[GENES] >= p).all().all()
    for subject in s[s.primary].itertuples():
        common = {
            "study": study,
            "donor": subject.donor,
            "group": subject.group,
            "history": subject.smoking_history,
        }
        side = {}
        for cell in ("Basal", "Ciliated"):
            col = subject.donor + "_" + cell
            n, depth = getattr(subject, cell), int(t[col])
            reads = g.loc[GENES, col].to_numpy()
            positives = p[col].to_numpy()
            assert (positives <= n).all() and np.array_equal(positives > 0, reads > 0)
            side[cell.lower()] = {
                "n": n,
                "depth": depth,
                "reads": reads,
                "positive": positives,
                "cp10k": 10000 * reads / depth,
                "prevalence": positives / n,
            }
        n0 = min(k["n"] for k in side.values())
        d0 = min(k["depth"] for k in side.values())
        for k in side.values():
            k["count_match"] = detection(k["depth"], k["reads"], d0)
            k["cell_match"] = detection(k["n"], k["positive"], n0)
        out = pd.DataFrame({"gene": GENES, **common, "min_n": n0, "min_depth": d0})
        for prefix, cols in side.items():
            for c, val in cols.items():
                out[f"{prefix}_{c}"] = val
        for name in ("cp10k", "prevalence", "count_match", "cell_match"):
            out["delta_" + name] = out["ciliated_" + name] - out["basal_" + name]
        yield out


def contrasts(frame):
    for (study, group, gene), z in frame.groupby(["study", "group", "gene"]):
        subsets = {"all": z}
        if study == "atlas":
            subsets["ten_cells"] = z[z.min_n >= 10]
            if group == "COPD":
                subsets["smoked"] = z[z.history == "yes"]
        else:
            subsets["twenty_cells"] = z[z.min_n >= 20]
        for sub, k in subsets.items():
            if len(k) == 0:
                continue
            assert k.donor.is_unique
            row = {
                "study": study,
                "group": group,
                "gene": gene,
                "subset": sub,
                "n": len(k),
            }
            for side in ["basal", "ciliated"]:
                row[side + "_detected"] = int((k[side + "_reads"] > 0).sum())
                row[side + "_median_cells"] = k[side + "_n"].median()
                for name in ("cp10k", "prevalence", "count_match", "cell_match"):
                    field = side + "_" + name
                    row[field] = k[field].mean()
            for name in ("cp10k", "prevalence", "count_match", "cell_match"):
                x = k["delta_" + name]
                row[name + "_shift"] = x.mean()
                row[name + "_median"] = x.median()
                row[name + "_higher"] = (x > 0).sum()
                row[name + "_tied"] = (x == 0).sum()
                row[name + "_low"], row[name + "_high"] = bootstrap(x)
            yield row


def culture(folder):
    x = paired(folder)
    timeline = course(folder / "cilia")
    n = len(SUBJECTS)
    for i, donor in enumerate(SUBJECTS):
        group = "COPD" if donor[0] == "C" else "Control"
        rows = pd.DataFrame({"basal": x.iloc[i], "late": x.iloc[i + n]}).reindex(GENES)
        yield (
            rows.rename_axis("gene")
            .reset_index()
            .assign(study="GSE137557", group=group, donor=donor)
        )
    for donor, t in timeline.groupby(level=0):
        rows = pd.DataFrame(
            {"basal": t.loc[donor, 0], "late": t.loc[donor, 28]}
        ).reindex(GENES)
        yield (
            rows.rename_axis("gene")
            .reset_index()
            .assign(study="GSE5264", group="Control", donor=str(donor))
        )


def decide(summary, arrays):
    copd = summary[(summary["group"] == "COPD") & (summary.subset == "all")].set_index(
        ["gene", "study"]
    )
    e = copd.loc[MAIN]
    x = arrays[
        (arrays["group"] == "COPD")
        & (arrays.gene == MAIN)
        & (arrays.study == "GSE137557")
    ]
    assert (
        e.n.to_dict() == {"atlas": 7, "rustam": 5} and x.donor.nunique() == len(x) == 6
    )
    return {
        "rustam_ge4_of5": bool(e.loc["rustam", "cp10k_higher"] >= 4),
        "positive_mean_equal_total_both": bool((e.count_match_shift > 0).all()),
        "positive_mean_equal_cells_both": bool((e.cell_match_shift > 0).all()),
        "differentiated_ge4_of6": bool((x.delta > 0).sum() >= 4),
        "foxj1_median_both_positive": bool(
            (copd.loc["FOXJ1", "cp10k_median"] > 0).all()
        ),
        "krt5_median_both_negative": bool((copd.loc["KRT5", "cp10k_median"] < 0).all()),
    }


def assess(folder, write):
    here = folder / "cilia"
    manifest = json.loads((here / "rustam.json").read_text())
    for study in ["atlas", "rustam"]:
        for f in [
            "scores.csv.gz",
            "depths.csv",
            "counts.csv.gz",
            "subjects.csv",
            "positive.csv",
        ]:
            filename = study + "_" + f
            b = (here / filename).read_bytes()
            manifest[filename + "_uncompressed_sha256"] = hashlib.sha256(
                gzip.decompress(b) if f.endswith(".gz") else b
            ).hexdigest()
    payload = json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if write:
        (HERE / "counts.json").write_text(payload)
    else:
        assert (HERE / "counts.json").read_text() == payload
    r = pd.concat(
        [*one_study(here, "atlas"), *one_study(here, "rustam")], ignore_index=True
    )
    stats = pd.DataFrame(contrasts(r))
    a = pd.concat(culture(folder), ignore_index=True)
    a["delta"] = a.late - a.basal
    checks = decide(stats, a)
    save("depth.csv", r, write)
    save("depth_summary.csv", stats, write)
    save("rustam_subjects.csv", pd.read_csv(here / "rustam_subjects.csv"), write)
    save("arrays.csv", a, write)
    save(
        "decision.csv",
        pd.DataFrame(list(checks.items()), columns=["condition", "met"]),
        write,
    )
    cols = [
        "study",
        "group",
        "subset",
        "n",
        "cp10k_higher",
        "cp10k_tied",
        "cp10k_shift",
        "count_match_shift",
        "cell_match_shift",
        "prevalence_shift",
    ]
    print(stats[stats.gene == MAIN][cols].round(4).to_string(index=False))
    print(
        a[a.gene == MAIN]
        .groupby(["study", "group"])
        .delta.agg(["count", "mean", lambda x: (x > 0).sum()])
    )
    print(checks, "\nAdditional differentiated inference:", all(checks.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    assess(args.folder, args.write)
