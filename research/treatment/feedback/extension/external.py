"""Match PRISM using only chemical identities, then check independent growth."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from refit import HERE, inventory, save
import dose
import growth
import viability


def coverage(write):
    table = inventory()
    m, _ = viability.coverage()
    keep = m[m.inchikey.isin(table.inchi)]
    keys = table[["study", "id", "inchi", "use"]].copy()
    n = keep.groupby("inchikey").size()
    keys["primary"] = keys.inchi.map(n).fillna(0).astype(int)
    if not keep.dose.between(2, 3).all() or keep.empty:
        raise ValueError("Outside the primary 2–3 µM rule")
    save(HERE / "coverage.csv", keys, write)
    layout = keep[["inchikey", "column_name", "dose"]].rename(
        columns={"inchikey": "key"}
    )
    save(HERE / "mapping.csv", layout, write)
    print(keys.groupby(["study", "use"]).primary.agg(["size", lambda x: (x > 0).sum()]))
    return layout, keys


def primary(layout, keys):
    x = growth.matrix()
    m = pd.read_csv(viability.local("18"), dtype=str, keep_default_na=False).set_index(
        "row_name", verify_integrity=True
    )
    keep = m.passed_str_profiling.eq("TRUE").reindex(x.index)
    if keep.isna().any() or keep.sum() != 568:
        raise ValueError("Unverified cell lines")
    v = growth.summarize(
        x.loc[keep], layout, pd.Index(sorted(keys.inchi.unique())), False
    )
    t = v.reset_index()[["key", "measurements", "lines"]]
    t["panel"] = np.where(v.lines >= 100, np.exp2(v.median_log2), np.nan)
    return t


def study(root, write):
    layout, keys = coverage(False)
    dose.verify(root, False)
    p = primary(layout, keys)
    match = p["key"].to_frame()
    match["inchikey"] = match.key
    links, measurements = dose.prism(root, match)
    q = pd.DataFrame(measurements)
    q = q[q.screen.eq("PRISM secondary") & q.anchor.isin([0.625, 2.5, 10])]
    if q.duplicated(["key", "anchor"]).any():
        raise ValueError("Repeated comparison")
    save(HERE / "secondary_links.csv", links, write)
    s = (
        q.pivot(index="key", columns="anchor", values="panel")
        .add_prefix("secondary_")
        .reset_index()
    )
    v = p.merge(s, on="key", how="left", validate="1:1")
    q = keys.merge(v, left_on="inchi", right_on="key", validate="m:1").drop(
        columns="key"
    )
    if not q.primary.equals(q.measurements):
        raise ValueError("Primary measurements changed")
    save(HERE / "growth.csv", q, write)
    print(q.groupby(["study", "use"]).panel.count())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.data is None:
        coverage(args.write)
    else:
        study(args.data, args.write)
