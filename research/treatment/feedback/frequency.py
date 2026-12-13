"""Locate which repeated choices account for each observed hit and warning difference."""

import argparse

import numpy as np
import pandas as pd

# isort: off
from membership import TASKS, directory, read, save


def counts(t, n):
    ids = t[[f"slot_{j}" for j in range(1, 6)]].to_numpy()
    if (
        len(t) != 1024
        or t.population.nunique() != 1024
        or ids.min() < 0
        or ids.max() >= n
        or (np.diff(np.sort(ids, axis=1)) == 0).any()
    ):
        raise ValueError("Bad compound index or population")
    return np.bincount(ids.ravel(), minlength=n)


def audit(d, write):
    root = directory(d)
    p = root / "stability"
    draws = read(p / "picks.csv.gz")
    lookup = read(p / "lookup.csv")
    np.testing.assert_array_equal(np.arange(len(lookup)), lookup["index"])
    q = (
        read(root / "measured.csv")
        .set_index("id", verify_integrity=True)
        .loc[lookup.id]
    )
    np.testing.assert_array_equal(q.inchi, lookup.inchi)
    paired = read(p / "paired.csv").set_index(
        ["method", "against"], verify_integrity=True
    )
    rows = []
    for method in ("Gaussian", "Elite mean", "Fresh uniform"):
        table = {
            mode: counts(t, len(q))
            for mode, t in draws[draws.method.eq(method)].groupby("mode")
        }
        full = table.pop("full")
        for mode, t in table.items():
            z = q.reset_index()[
                ["group", "id", "compound", "warning", "outcome", "reward"]
            ].copy()
            z["frequency"] = full
            z["comparison"] = t
            delta = full - t
            z["difference"] = delta
            z["hits"] = delta * z.outcome.eq("pass")
            z["warnings"] = delta * z.warning
            z["net"] = delta * z.reward
            r = paired.loc[(method, mode)]
            np.testing.assert_array_equal(
                z[["hits", "warnings", "net"]].sum().values,
                r[["hits_delta", "warning_delta", "net_delta"]].values * 1024,
            )
            rows.append(z.assign(method=method, against=mode))
    out = pd.concat(rows, ignore_index=True)
    save(p / "frequencies.csv.gz", out, write)
    shifts = []
    for (method, mode), v in out.groupby(["method", "against"]):
        groups = v.groupby("group")[["hits", "warnings", "net"]].sum()
        for k, u in groups.items():
            s = u.sum()
            shifts.append(
                {
                    "method": method,
                    "against": mode,
                    "metric": k,
                    "net_change": s / 1024,
                    "after_drop_min": (s - u.max()) / 1024,
                    "after_drop_max": (s - u.min()) / 1024,
                    "most_increase": u.idxmax(),
                    "most_decrease": u.idxmin(),
                }
            )
    save(p / "drop_credit.csv", pd.DataFrame(shifts), write)
    print(d)
    print(
        out[out.method.eq("Gaussian") & out.against.eq("no_cellgemma") & out.warning][
            ["compound", "frequency", "comparison", "warnings"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    for d in TASKS:
        audit(d, p.parse_args().write)
