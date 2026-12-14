"""Hold drug identity fixed and test the full A549 series against four airway directions."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
HOME = HERE.parent
BASE = HOME.parent
sys.path.insert(0, str(HOME))
# isort: off
from levels import extract, read, registry, save, place, opposition
import dose
import growth

sys.path.insert(0, str(BASE / "hsp90"))
from windows import smoking
from paired_stats import unit

DRUG = "CHEMBL181"


def counts():
    t = read(place("copd") / "viability_links.csv", keep_default_na=False)
    t = t[t.key.eq(DRUG)]
    if len(t) != 1 or not t.inchikey.eq("GDLBFKVLRPITMI-UHFFFAOYSA-N").all():
        raise ValueError("Unknown treatment")
    x = growth.matrix()
    cells = pd.read_csv(dose.local("18"), keep_default_na=False, dtype=str).set_index(
        "row_name"
    )
    keep = cells.passed_str_profiling.eq("TRUE").reindex(x.index)
    if keep.sum() != 568 or keep.isna().any():
        raise ValueError("STR quality")
    m = growth.summarize(x.loc[keep], t, pd.Index([DRUG]), True)
    return (
        m.reset_index()
        .rename(
            columns={
                "growth": "historical_half_threshold",
                "A549": "A549_half_threshold",
                "cross_line": "median_half_threshold",
            }
        )
        .assign(
            A549_below_80pct=np.exp2(m.A549_log2.iloc[0]) < 0.8,
            concentration=t.dose.iloc[0],
            A549_ratio=np.exp2(m.A549_log2.iloc[0]),
            median_ratio=np.exp2(m.median_log2.iloc[0]),
        )
    )


def prior():
    t = read(HOME / "levels.csv.gz")
    return t[t.study.eq("copd") & t.key.eq(DRUG)].sort_values("pert_dose")


def concentrations(t):
    x = read(HOME / "exposures.csv.gz")
    record = x[(x.key == DRUG) & (x.panel == "rna") & (x.study == "copd")]
    ref = record.unbound.item()
    u = t.pert_dose.unique()
    out = []
    for name, peak, frac in [
        ("Compiled", record.total.item(), ref / record.total.item()),
        ("Test upper bound", 5830 / 230.7, 0.10),
        ("Reference upper bound", 4990 / 230.7, 0.10),
        (
            "Compiled divided by three",
            record.total.item(),
            ref / record.total.item() / 3,
        ),
    ]:
        ceiling = peak * frac
        high = max(u[u <= ceiling])
        low = max(u[u <= high / 2])
        hit = set(t.pert_dose[t.pass_rna == "pass"])
        out.append(
            {
                "reference": name,
                "total": peak,
                "binding_fraction": 1 - frac,
                "free_limit": ceiling,
                "high": high,
                "low": low,
                "both_pass": bool({high, low} <= hit),
                "mouse_over_free": 10 / ceiling,
            }
        )
    return pd.DataFrame(out)


def peers(a, line):
    v = a[a.project.eq(line.project) & a.pert_dose.eq(line.pert_dose) & a.key.ne(DRUG)]
    if not len(v):
        return pd.Index([])
    return v


def series(data):
    frame, values = extract(registry(), False, False)
    a = frame.loc[frame.study.eq("copd") & frame.in_matrix].copy()
    a["project"] = a.sig_id.str.split("_", n=1).str[0]
    t = a[a.key.eq(DRUG)].sort_values(["project", "pert_dose"]).reset_index(drop=True)
    original = prior()
    if len(t) != 12 or not set(t.pert_dose) == set(original.pert_dose):
        raise ValueError("Assay loss")
    axis = read(place("copd") / "direction.csv").set_index(
        "gene", verify_integrity=True
    )
    np.testing.assert_array_equal(axis.index, values.columns)
    contrast = axis.direct.to_numpy()
    cut = original.threshold.unique().item()
    x = values.loc[t.sig_id].to_numpy()
    strata = smoking(data, values.columns)
    t["rna"] = opposition(x, contrast)
    t["threshold"] = cut
    t["original"] = t.rna.gt(cut)
    cols = []
    for name, idx, vec in strata:
        t[name] = unit(x[:, idx]) @ vec
        cols.append(name)
    t["same_sign"] = t[cols].gt(0).sum(1)
    for i, r in t.iterrows():
        group = peers(a, r)
        if len(group) == 0:
            t.loc[i, "background_n"] = 0
            continue
        q = values.loc[group.sig_id].copy()
        q.index = group.key
        y = q.groupby(level=0).mean().to_numpy()
        center = y.mean(0)
        z = opposition(y, contrast)
        row = x[i] - center
        t.loc[i, "background_n"] = len(y)
        t.loc[i, "background_pass"] = int((z > cut).sum())
        t.loc[i, "background_median"] = np.median(z)
        t.loc[i, "as_high"] = int((z >= r.rna).sum())
        t.loc[i, "adjusted"] = opposition(row[None, :], contrast)[0]
        t.loc[i, "adjusted_airway_positive"] = sum(
            (unit(row[idx]) @ vec) > 0 for _, idx, vec in strata
        )
    for u, g in t.groupby("pert_dose"):
        z = opposition(values.loc[g.sig_id].mean(0).values[None, :], contrast)[0]
        np.testing.assert_allclose(
            z, original.score[original.pert_dose.eq(u)].item(), atol=1e-12, rtol=0
        )
    return t


def run(data, write):
    s = series(data)
    p = concentrations(prior())
    v = counts()
    for f, a in [("record", s), ("plasma", p), ("growth", v)]:
        save(HERE / (f + ".csv"), a, write)
    print(
        s[
            [
                "project",
                "pert_dose",
                "is_hiq",
                "rna",
                "background_n",
                "background_pass",
                "adjusted",
                "same_sign",
                "adjusted_airway_positive",
            ]
        ].to_string(index=False)
    )
    print(p.to_string(index=False))
    print(v.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    run(args.data, args.write)
