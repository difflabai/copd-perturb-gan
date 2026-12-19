"""Count available repeat examples. These development rows cannot validate a ranking."""

import argparse
import hashlib
from itertools import combinations

import pandas as pd

from common import PINS, load, publish, same, scope
from family_fit import full
from matching_inputs import LEVEL, OUT, compressed
from matching_pairs import STAGES

VIEWS = ["direct", "separate"]


def measurement(d, plan):
    root = scope(d)
    cut = load(root / "individual_wells/cutoffs.csv").set_index("view").cutoff
    data = load(root / "wider_plates/levels.csv.gz")
    if not data[data.held.eq(0)][LEVEL].merge(plan, on=LEVEL, validate="1:1").shape[
        0
    ] == len(plan):
        raise ValueError("Must be unreserved development compounds")
    levels = plan[[*LEVEL, "family", "plates", "name"]].merge(
        data[data.held.eq(0)], on=[*LEVEL, "plates"], how="left", validate="1:1"
    )
    raw = load(root / "wider_plates/plates.csv.gz")
    p = levels[LEVEL].merge(raw, on=LEVEL, validate="1:m").sort_values([*LEVEL, "rank"])
    if p.duplicated([*LEVEL, "rna_plate"]).any() or not p.rna_plate.map(
        lambda v: hashlib.sha256(("well-review-20261216|" + v).encode()).hexdigest()
    ).equals(p["rank"]):
        raise ValueError("Plate identity or order")
    by = p.groupby(LEVEL)
    if len(p) != levels.plates.sum() or not set(levels.growth) <= {
        "warning",
        "unknown",
        "clear",
    }:
        raise ValueError("Missing plates or growth flags")
    ix = pd.MultiIndex.from_frame(levels[LEVEL])
    same(by.size().reindex(ix), levels.plates)
    info = levels[[*LEVEL, "name", "family", "plates", "anchor", "growth"]].copy()
    for view in VIEWS:
        first = "first" if view == "direct" else "first_pg"
        rest = "later_" + view
        low = "min_" + view
        fields = [view, first, rest, low]
        if levels[fields].isna().any().any() or levels.plates.lt(2).any():
            raise ValueError("Missing repeats")
        same(levels[first], by[view].first().reindex(ix))
        same(levels[low], by[view].min().reindex(ix))
        info["cut_" + view] = cut[view]
        info["first_" + view] = levels[first]
        info[rest] = levels[rest]
        info[low] = levels[low]
        info["aggregate_" + view] = levels[view]
        info["split_" + view] = levels[[first, rest]].min(axis=1) > cut[view]
        info["every_" + view] = levels[[view, low]].min(axis=1) > cut[view]
    return info


def amounts(levels, view):
    rows = []
    for _, g in levels.groupby("key"):
        for a, b in combinations(g.sort_values("pert_dose").itertuples(), 2):
            if 2 * a.pert_dose > b.pert_dose:
                continue
            growth = (
                "warning"
                if "warning" in (a.growth, b.growth)
                else "unknown"
                if "unknown" in (a.growth, b.growth)
                else "clear"
            )
            distinct = growth == "clear" and a.anchor != b.anchor
            rows.append(
                {
                    "key": a.key,
                    "name": a.name,
                    "family": a.family,
                    "view": view,
                    "low": a.pert_dose,
                    "high": b.pert_dose,
                    "split": getattr(a, "split_" + view)
                    and getattr(b, "split_" + view),
                    "every": getattr(a, "every_" + view)
                    and getattr(b, "every_" + view),
                    "growth": growth,
                    "distinct": distinct,
                }
            )
    return pd.DataFrame(rows)


def count(d, levels):
    summary = []
    examples = []
    for view in VIEWS:
        pairs = amounts(levels, view)
        examples.append(pairs[pairs.split | pairs.every].copy())
        for test in ("split", "every"):
            for rule in ("all", *STAGES):
                t = pairs
                if rule != "all":
                    edges = load(OUT / d / f"{rule}_edges.csv.gz")
                    keys = pd.concat(
                        [
                            edges[[a, "low", "high"]].rename(columns={a: "key"})
                            for a in ("a", "b")
                        ]
                    ).drop_duplicates()
                    t = keys.merge(pairs, on=["key", "low", "high"], validate="1:1")
                    if len(t) != len(keys):
                        raise ValueError("Lost a training pair")
                    if view == "direct" and test == "split":
                        cut = levels.cut_direct.unique().item()
                        for drug in ("a", "b"):
                            y = edges[[drug, "low", "high"]].rename(
                                columns={drug: "key"}
                            )
                            joined = y.merge(
                                t, on=["key", "low", "high"], validate="m:1", how="left"
                            )
                            if not joined.split.eq(
                                edges["minimum_" + drug] > cut
                            ).all():
                                raise ValueError("Training target changed")
                pos = t[t[test]]
                clear = pos[pos.growth.eq("clear")]
                summary.append(
                    {
                        "disease": d,
                        "view": view,
                        "test": test,
                        "panel": rule,
                        "drugs": t.key.nunique(),
                        "families": t.family.nunique(),
                        "amount_pairs": len(t),
                        "positive_pairs": len(pos),
                        "positive_drugs": pos.key.nunique(),
                        "positive_families": pos.family.nunique(),
                        "all_warnings": sum(
                            a.growth.eq("warning").all() for _, a in pos.groupby("key")
                        ),
                        "clear": clear.key.nunique(),
                        "distinct_growth": clear[clear.distinct].key.nunique(),
                    }
                )
    return pd.DataFrame(summary), pd.concat(examples, ignore_index=True)


def run(check=False):
    summary = []
    hits = []
    for d in PINS:
        levels = measurement(d, full(d))
        earlier = load(OUT / d / "training.csv.gz")
        z = earlier[LEVEL].merge(levels, on=LEVEL, validate="1:1", how="left")
        same(z.first_direct, earlier["first"])
        same(z.later_direct, earlier.later_direct)
        compressed(OUT / d / "observations.csv.gz", levels, check)
        s, c = count(d, levels)
        hits.append(c.assign(disease=d))
        summary.append(s)
    q = pd.concat(summary, ignore_index=True)
    publish(OUT / "examples.csv", q, check)
    publish(OUT / "signals.csv", pd.concat(hits, ignore_index=True), check)
    print(
        q[(q.view == "direct") & ((q.panel == "all") | (q.test == "split"))].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
