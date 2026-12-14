"""Check frozen alveolar predictions on whole held donors and a second study."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from alveolar import (
    HERE,
    KEYS,
    class_means,
    detect,
    empirical,
    expression,
    gene_matrix,
    save,
    spaces,
)


def check(cohort, y, donor, data, genes, pred):
    """Retain zero ties. A single positive cell establishes only detection."""
    control, case = class_means(data, y, donor)
    if (
        set(control.index) & set(case.index)
        or len(control) + len(case) != 4
        or min(len(control), len(case)) == 0
    ):
        raise ValueError("Donor overlap or count")
    truth = empirical((control, case))
    out = pd.DataFrame(
        {
            "evaluation": cohort,
            "gene": genes,
            "n_control": len(control),
            "n_copd": len(case),
            **detect(data, donor),
            "control": control.mean().to_numpy(),
            "copd": case.mean().to_numpy(),
            "delta": truth,
        }
    )
    scores = []
    for key in KEYS + ["zero"]:
        a = np.zeros_like(truth) if key == "zero" else pred.loc[genes, key].to_numpy()
        out[key] = a
        if not np.isfinite(a + truth).all():
            raise ValueError("Non-finite expression")
        positive = a * truth > 0
        negative = a * truth < 0
        zero_error = (a == 0) ^ (truth == 0)
        ties = (a == 0) & (truth == 0)
        if not np.all(positive | negative | ties | zero_error):
            raise ValueError("Missing comparison")
        scores.append(
            {
                "evaluation": cohort,
                "method": key,
                "genes": len(a),
                "same_direction": positive.sum(),
                "opposite": negative.sum(),
                "both_zero": ties.sum(),
                "zero_error": zero_error.sum(),
                "exact_sign": (positive | ties).sum(),
                "mse": np.mean((a - truth) ** 2),
            }
        )
    return out, scores


def compare(folder, write):
    x, genes, donors = gene_matrix(
        folder, pd.read_csv(HERE / "genes.csv", keep_default_na=False)
    )
    raw = pd.read_csv(HERE / "alveolar_genes.csv", float_precision="round_trip")
    if (
        set(raw.gene) != set(genes)
        or raw.duplicated(["gene", "fold"]).any()
        or len(raw) != 3 * len(genes)
    ):
        raise ValueError("Fold coverage changed")
    rows = []
    scores = []
    seen = set()
    for s in spaces(folder):
        if seen.intersection(s.test):
            raise ValueError("Repeated donor")
        seen.update(s.test)
        np.testing.assert_array_equal(donors, s.donor)
        mask = np.isin(donors, s.test)
        frame, metric = check(
            s.name,
            s.labels[mask],
            donors[mask],
            x[mask],
            genes,
            raw[raw.fold.eq(s.name)].set_index("gene"),
        )
        rows.append(frame)
        scores.extend(metric)
    ex, names, meta = expression(folder, "GSE171541_")
    ext = meta.donor.to_numpy(str)
    if seen.intersection(ext) or len(seen) != 12:
        raise ValueError("Conflicting donor IDs")
    common = genes.intersection(names)
    if (
        meta.copd.dtype != np.dtype(bool)
        or meta.groupby("donor").copd.first().sum() != 2
    ):
        raise ValueError("External labels")
    frame, metric = check(
        "GSE171541",
        meta.copd.to_numpy(int),
        ext,
        ex[:, names.get_indexer(common)].toarray().astype(float),
        common,
        raw.groupby("gene")[KEYS].mean(),
    )
    rows.append(frame)
    scores.extend(metric)
    details = pd.concat(rows, ignore_index=True)
    audit = pd.DataFrame(scores)
    save(HERE / "alveolar_held.csv", details, write)
    save(HERE / "alveolar_errors.csv", audit, write)
    print(audit.pivot(index="evaluation", columns="method", values="mse"))
    print(details.loc[details.gene.eq("CHRM3")].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    compare(a.folder, a.write)
