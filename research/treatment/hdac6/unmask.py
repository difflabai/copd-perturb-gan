"""Apply the locked inhibition thresholds and require same-paper bounds for auxiliary panels."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from chemistry import DATE, HERE, exact, named, output, process, split
from predict import success

OTHER = [2, 3, 8]
ALL = [6, 1, *OTHER, 5]


def intervals(df):
    # A reported lower limit for 6 or upper limit for another enzyme cannot
    # establish a margin. Propagate unknown sides through log concentration medians.
    t = df.loc[df.relation.isin(["<", "<=", "=", ">=", ">"])].copy()
    assert t.nm.gt(0).all()
    t["edge"] = np.log10(t.nm)
    t.loc[t.isoform.eq(6) & t.relation.isin([">", ">="]), "edge"] = np.inf
    t.loc[t.isoform.ne(6) & t.relation.isin(["<", "<="]), "edge"] = -np.inf
    w = (
        t.groupby(["key", "paper", "isoform"])
        .edge.median()
        .unstack()
        .reindex(columns=ALL)
    )
    w = w.loc[w[6].notna() & w[1].notna()]
    out = pd.DataFrame(index=w.index)
    out["covers_pair"] = True
    out["exact_pair"] = out.index.isin(exact(df).index)
    out["clears_pair"] = success(w[[6, 1]].to_numpy())
    for k in OTHER + [5]:
        out[f"measured_{k}"] = w[k].notna()
        out[f"clears_{k}"] = out.clears_pair & success(w[[6, k]].to_numpy())
    out["covers_I"] = w[OTHER].notna().all(axis=1)
    out["clears_I"] = out[[f"clears_{i}" for i in OTHER]].all(axis=1)
    out["covers_full"] = out.covers_I & out.measured_5
    out["clears_full"] = out.clears_I & out.clears_5
    out["six_upper"] = 10 ** w[6]
    for n in [1, *OTHER, 5]:
        out[f"lower_{n}"] = 10 ** w[n]
    return out


def details(df):
    paired = exact(df)
    med = paired.groupby("key").median()
    med["confirm"] = success(med[["six", "one"]].to_numpy())
    med["papers"] = paired.groupby("key").size()
    med["documents_pass"] = (
        pd.Series(success(paired.to_numpy()), index=paired.index).groupby("key").sum()
    )
    w = intervals(df)
    flags = w.select_dtypes(include="bool").groupby("key").any()
    return flags.join(med), w


def assign(folder, write):
    catalog = pd.read_csv(HERE / "catalog.csv")
    panel = named(folder)
    df, digest, previous = process(folder, panel, True, ALL)
    output(digest.iloc[:2], "sources", False)
    output(digest, "all_sources", write)
    train, test = split(df, previous, panel)
    assert set(catalog.loc[catalog.phase.eq("train"), "key"]) == set(train.key)
    assert set(catalog.loc[catalog.phase.eq("later"), "key"]) == set(test.key)
    later = df.loc[(df.year > DATE) & ~df.key.isin(previous) & ~df.key.isin(panel.key)]
    selected = df.loc[df.key.isin(panel.key)]
    values, bounds = details(later)
    named_vals, named_bounds = details(selected)
    all_test = catalog.query('phase!="train"')[["key", "phase", "name", "molecule"]]
    outcomes = all_test.join(pd.concat([values, named_vals]), on="key", validate="1:1")
    assert outcomes.loc[outcomes.phase.eq("later"), "confirm"].notna().all()
    output(outcomes, "measured", write)
    results = []
    for label, data in [
        ("all_later", values),
        ("exact_later", values.loc[values.confirm.notna()]),
        ("named", named_vals),
    ]:
        results.append(
            {
                "scope": label,
                "eligible": len(data),
                "any_limited_no_exact_pair": sum(~data.exact_pair & data.clears_pair),
                "pair_confirmed": data.clears_pair.sum(),
                "class_I_covered": data.covers_I.sum(),
                "class_I_confirmed": data.clears_I.sum(),
                "full_covered": data.covers_full.sum(),
                "full_confirmed": data.clears_full.sum(),
            }
        )
    output(pd.DataFrame(results), "additional", write)
    keep = set(pd.read_csv(HERE / "picks.csv").key)
    important = bounds.loc[
        bounds.index.get_level_values("key").isin(keep) | bounds.clears_I
    ]
    important = pd.concat([important, named_bounds]).reset_index()
    names = (
        pd.concat([later, selected])
        .groupby(["key", "paper"])[["molecule", "year"]]
        .min()
    )
    important = important.join(names, on=["key", "paper"]).join(
        panel.set_index("key").name, on="key"
    )
    output(important, "documents", write)
    print(
        "assessed",
        len(test.key.unique()),
        "time-held and",
        len(panel),
        "named compounds",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    assign(args.folder, args.write)
