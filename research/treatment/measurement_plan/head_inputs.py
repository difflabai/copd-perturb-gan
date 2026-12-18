"""Match two medicines on all measured levels and identical reference cell lines."""

import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import coverage_inputs as prior
import gemma_inputs as old
from common import HERE, PINS, load, publish, scope
from coverage_inputs import CELLS, GROUP, LIST, UPPER
from coverage_scores import OUTCOME
from family_panels import grids
from gemma_inputs import LEVEL

OUT = HERE / "head_to_head"
PRIMARY = "highest"
MOST = "most lines"
PAIR = ["key", "low", "high"]
BASE = ["a", "b"]
EXPECTED = {
    "copd": (1221, 112, 2503, 662),
    "osteo": (1260, 122, 2633, 601),
    "alz": (39, 7, 20, 7),
}


def eligible(refs, cap):
    # An option has qualifying repeats at both amounts on every listed line.
    return {
        (l, h): refs[l] & refs[h]
        for l, h in combinations(sorted(refs), 2)
        if l > 0 and 2 * l <= h <= min(cap, UPPER) and len(refs[l] & refs[h]) >= 3
    }


def joins(options, family, previous):
    edges = defaultdict(list)
    for (low, high), valid in sorted(options.items()):
        for a, b in combinations(sorted(valid), 2):
            if family[a] == family[b]:
                continue
            lines = valid[a] & valid[b]
            if len(lines) < 3:
                continue
            edges[a, b].append((high, low, len(lines), "|".join(sorted(lines))))
    records = []
    for (a, b), items in sorted(edges.items()):
        old = any(previous.get(a) == previous.get(b) == (l, h) for h, l, _, _ in items)
        for how, best in (
            (PRIMARY, max(items)),
            (MOST, max(items, key=lambda x: (x[2], x[0], x[1]))),
        ):
            h, l, n, lines = best
            records.append(
                {
                    "a": a,
                    "b": b,
                    "low": l,
                    "high": h,
                    "n": n,
                    "lines": lines,
                    "choices": len(items),
                    "earlier": old,
                    "rule": how,
                }
            )
    return pd.DataFrame(records)


def study(d, full):
    root = scope(d)
    f = load(root / "growth_transfer/families.csv")
    z = load(root / "matched_cells/cohort.csv")
    pk = z[z.fold.lt(0)][LIST].merge(f[["key", "inchikey"]], on="key", validate="1:1")
    x = full.merge(pk[["key", "inchikey"]], on="inchikey", validate="m:1")
    if len(pk) != z.fold.lt(0).sum() or not x.sample_id.is_unique:
        raise ValueError("Parent ID")
    own = x.line.eq(CELLS[d])
    source = (~own) & ~x.rna_plate.isin(full.loc[full.line.eq(CELLS[d]), "rna_plate"])
    if d == "alz":
        source &= x.line.ne("NEU")
    available = x[source & ~x.blocked]
    targ = x[own & ~x.blocked]
    counts = targ.groupby(LEVEL).rna_plate.nunique().rename("actual")
    q = load(
        root / "individual_wells/levels.csv.gz", usecols=["role", *LEVEL, "plates"]
    )
    q = q[(q.role == "listed") & (q.plates >= 2)].merge(pk, on="key", validate="m:1")
    t = q.join(counts, on=LEVEL, validate="1:1")
    t = t[t.plates.eq(t.actual) & t.pert_dose.le(t.free_peak) & t.pert_dose.le(UPPER)]

    valid = available.groupby(GROUP).rna_plate.nunique().rename("plates").reset_index()
    valid = valid[valid.plates.ge(2)].merge(t[LEVEL], on=LEVEL, validate="m:1")
    refs = grids(valid)
    earlier = load(HERE / "coverage" / d / "ranks.csv")
    previous = earlier[earlier.comparison.eq(OUTCOME) & earlier.n.ge(3)]
    was = {r.key: (r.low, r.high) for r in previous.itertuples()}
    families = pk.set_index("key").family.to_dict()
    if set(families.values()) & set(z[z.fold.ge(0)].family):
        raise ValueError("Held relatives")
    combos = []
    groups = defaultdict(dict)
    for r in pk.itertuples(index=False):
        if pd.isna(r.free_peak) or r.free_peak <= 0:
            continue
        for (low, high), cells in eligible(refs.get(r.key, {}), r.free_peak).items():
            groups[low, high][r.key] = cells
            combos.append(
                {
                    "key": r.key,
                    "name": r.name,
                    "family": r.family,
                    "low": low,
                    "high": high,
                    "lines": "|".join(sorted(cells)),
                    "n": len(cells),
                    "free_peak": r.free_peak,
                    "previous": was.get(r.key) == (low, high),
                }
            )
    all_pairs = pd.DataFrame(combos).sort_values(PAIR, ignore_index=True)
    if (
        set(was) != set(all_pairs.key)
        or all_pairs.duplicated(PAIR).any()
        or all_pairs.previous.sum() != len(was)
    ):
        raise ValueError("Changed eligible drugs")
    a = joins(groups, families, was)
    main = a[a.rule.eq(PRIMARY)]
    if (
        (len(all_pairs), len(was), len(main), main.earlier.sum()) != EXPECTED[d]
        or a.duplicated(BASE + ["rule"]).any()
        or len(a) != len(main) * 2
    ):
        raise ValueError("Unexpected matches")
    req = all_pairs.assign(line=all_pairs.lines.str.split("|", regex=False)).explode(
        "line"
    )
    need = pd.concat(
        [
            req[["key", side, "line"]].rename(columns={side: "pert_dose"})
            for side in ("low", "high")
        ],
        ignore_index=True,
    ).drop_duplicates()
    samples = need.merge(available, on=GROUP, validate="1:m")
    n = need.groupby(LEVEL).size().rename("n").reset_index()
    design = n.merge(
        t[[*LEVEL, "family", "free_peak", "name", "fold", "plates", "inchikey"]],
        on=LEVEL,
        validate="1:1",
    )
    prompts = load(old.OUT / d / "prompts.csv")
    design["new"] = ~pd.MultiIndex.from_frame(design[LEVEL]).isin(
        pd.MultiIndex.from_frame(prompts[LEVEL])
    )
    if (
        not samples.sample_id.is_unique
        or set(samples.rna_plate) & set(x[own].rna_plate)
        or len(samples.groupby(GROUP)) != len(need)
        or len(n) != len(design)
        or design.fold.ge(0).any()
        or design.n.lt(3).any()
        or not samples.groupby(GROUP).rna_plate.nunique().ge(2).all()
    ):
        raise ValueError("Incomplete support")
    keep = GROUP + ["sample_id", "project_code", "rna_plate", "rna_well", "pert_id"]
    return (
        design.assign(disease=d),
        samples[keep].sort_values("sample_id").assign(disease=d, panel="shared"),
        all_pairs,
        a,
    )


def roster(d):
    x = load(OUT / "design.csv")
    t = x[x.disease.eq(d) & x.new].copy()
    t["comparison"] = t.pert_dose.map(lambda p: "extra " + str(p))
    return t.reset_index(drop=True)


def prompts(d):
    with patch.object(old, "roster", roster):
        return old.prompts(d)


def build(cache, lincs, legacy, check):
    raw = prior.materials(pd.read_parquet(cache / "all.parquet"), lincs, legacy, True)
    studies = [study(d, raw) for d in PINS]
    for key, i in [("design", 0), ("reference_samples", 1)]:
        t = pd.concat([v[i] for v in studies], ignore_index=True)
        publish(OUT / (key + ".csv"), t, check)
        print(key, len(t), t.sample_id.nunique() if i else int(t.new.sum()))
    for d, (x, y, combos, a) in zip(PINS, studies, strict=True):
        for key, t in [("prompts", prompts(d)), ("all_pairs", combos), ("design", a)]:
            publish(OUT / d / (key + ".csv"), t, check)
        print(d, len(x), int(x.new.sum()), len(y), len(combos), len(a) // 2)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["cache", "lincs", "legacy"]:
        p.add_argument(k, type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--workers", type=int, default=0)
    args = p.parse_args()
    if args.workers:
        with patch.object(prior, "OUT", OUT):
            prior.fetch(args.cache, args.lincs, args.workers)
    else:
        build(args.cache, args.lincs, args.legacy, args.check)
