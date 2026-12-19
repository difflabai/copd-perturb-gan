"""Select measurements for the open two-amount questions from study layouts only."""

from pathlib import Path
import argparse
import os

import numpy as np
import pandas as pd
import assemble
from comparable_data import precision, read, save, OUT

DESIGN = ["key", "source", "level"]
LEADS = [
    "disease",
    "key",
    "name",
    "family",
    "low",
    "high",
    "under_peak",
    "warning",
    "direct_open",
]
GROUP = ["disease", "key", "source"]
FILE = Path("predictions") / "planned.csv"
TARGET = "../measurement_plan/expanded/support.csv"


def control(t):
    return t[
        t.identity.eq("exact")
        & t.n.ge(100)
        & (
            (t.series.eq(1) & t.control.eq("NC-0"))
            | (t.series.eq(2) & t.control.eq("NC-1"))
        )
    ].copy()


def inventory():
    return read(TARGET)[LEADS].rename(columns={"warning": "earlier_warning"})


def outside():
    z = read("families.csv")
    z = z[z.role.isin(["listed", "no features", "development"])]
    files = Path(os.environ["PRISM"])
    assemble.verify(files, assemble.FILES)
    a, _ = assemble.panels(Path(os.environ["NCI2"]), files, z)
    a["level"] = precision(a.level)
    if a.duplicated(DESIGN).any():
        raise ValueError("Measurement identity changed")
    return a


def nearest(t, layout):
    if t.duplicated(GROUP[:2]).any() or not t.high.gt(t.low).all() or t.low.min() <= 0:
        raise ValueError("Invalid question")
    if (
        layout.duplicated(DESIGN).any()
        or set(layout.columns) != set(DESIGN)
        or not layout.level.gt(0).all()
    ):
        raise ValueError("Invalid layout")
    x = t.merge(layout, on="key", how="inner", validate="m:m")
    targets = []
    for k in ("low", "high"):
        z = x.copy()
        z["fold"] = np.maximum(z.level / z[k], z[k] / z.level)
        a = (
            z[z.fold.le(2)]
            .sort_values([*GROUP, "fold", "level"])
            .drop_duplicates(GROUP)
        )
        targets.append(
            a[GROUP + ["level", "fold"]].rename(
                columns={"level": k + "_test", "fold": k + "_fold"}
            )
        )
    a = targets[0].merge(targets[1], on=GROUP, how="outer", validate="1:1")
    h = (
        t.merge(a, on=GROUP[:2], how="left", validate="1:m")
        .sort_values(GROUP)
        .reset_index(drop=True)
    )
    h["matched"] = h.high_test.gt(h.low_test)
    return h


def plan(check):
    t = inventory()
    if len(t) != 162:
        raise ValueError("Changed target")
    a = outside()
    filename = Path(os.environ["GROW"]) / "panel.parquet"
    a.to_parquet(filename, index=False)
    b = control(read("sanger_layout.csv.gz"))
    layout = pd.concat([x[DESIGN] for x in (a, b)], ignore_index=True)
    result = nearest(t, layout)
    save(FILE, result, check)
    print(
        result.groupby("disease").agg(
            drugs=("key", "nunique"), pairs=("matched", "sum")
        )
    )
    print(result.groupby(["disease", "key"]).matched.any().groupby(level=0).sum())


def locked():
    t = read(OUT / FILE)
    if (
        not t[["disease", "key"]]
        .drop_duplicates()
        .reset_index(drop=True)
        .equals(inventory().sort_values(GROUP[:2])[GROUP[:2]].reset_index(drop=True))
    ):
        raise ValueError("Lost questions")
    return t


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    plan(p.parse_args().check)
