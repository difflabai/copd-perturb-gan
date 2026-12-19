"""Separate experiment codes before any model is trained. Read only plate metadata."""

import argparse
from collections import Counter

import pandas as pd

import expanded_inputs as ei
import family_fit as ff
import head_rank as hr
import matching_inputs as mi
from batch_control import OUT
from common import PINS, load, publish, scope
from gemma_inputs import LEVEL
from head_inputs import PRIMARY

SIZE = 6
PLATE = [*LEVEL, "rna_plate"]


def rosters(d):
    before = load(mi.OUT / d / "training.csv.gz", usecols=mi.FIELDS)
    add = ei.data(d)
    development = pd.concat([before[mi.FIELDS], add[mi.FIELDS]], ignore_index=True)
    listing = load(hr.OUT / "design.csv")
    held = listing.loc[listing.disease.eq(d), mi.FIELDS].reset_index(drop=True)
    mi.disjoint(development.assign(label=0), held)
    design = load(hr.OUT / d / "design.csv")
    primary = design[design.rule.eq(PRIMARY)].reset_index(drop=True)
    return development, held, primary


def prefixes(t):
    if (
        t.rna_plate.isna().any()
        or t.rna_plate.str.strip().eq("").any()
        or t.duplicated(PLATE).any()
    ):
        raise ValueError("Missing or repeated plate")
    return t.rna_plate.str.split("_").str[0]


def plate_table(d, base, reference, folder):
    raw = load(scope(d) / folder / "plates.csv.gz", usecols=PLATE)
    target = raw.merge(base[LEVEL], on=LEVEL, validate="m:1")
    idx = pd.MultiIndex.from_frame(base[LEVEL])
    if (
        not idx.is_unique
        or not target.groupby(LEVEL)
        .size()
        .reindex(idx)
        .eq(base.plates.to_numpy())
        .all()
    ):
        raise ValueError("Wrong target plate coverage")
    other = pd.concat(
        [load(f / d / "plates.csv", usecols=[*PLATE, "line"]) for f in reference],
        ignore_index=True,
    )
    if (
        other.duplicated([*PLATE, "line"]).any()
        or set(target.rna_plate) & set(other.rna_plate)
        or not idx.isin(pd.MultiIndex.from_frame(other[LEVEL])).all()
        or not pd.MultiIndex.from_frame(other[LEVEL]).isin(idx).all()
        or other.groupby([*LEVEL, "line"]).rna_plate.nunique().min() < 2
        or not other.groupby(LEVEL)
        .line.nunique()
        .reindex(idx)
        .eq(base.n.to_numpy())
        .all()
    ):
        raise ValueError("Reference plate coverage changed")
    # Multiplexed plates may have several lines for one drug. Count the physical plate once.
    data = pd.concat(
        [
            target[PLATE].assign(source="target"),
            other[PLATE].drop_duplicates().assign(source="other"),
        ],
        ignore_index=True,
    )
    data["code"] = prefixes(data)
    return data


def groups(codes, n=SIZE):
    freq = Counter(codes)
    if len(freq) < n or any(not c for c in freq):
        raise ValueError("Missing comparison groups")
    blocks = []
    sizes = []
    group = {}
    for c in sorted(freq, key=lambda s: (-freq[s], sorted(s))):
        if len(blocks) < n:
            group[c] = len(blocks)
            blocks.append(c)
            sizes.append(freq[c])
        else:
            j = min(
                range(n),
                key=lambda i: (len(c - blocks[i]), len(blocks[i]), sizes[i], i),
            )
            group[c] = j
            blocks[j] = blocks[j] | c
            sizes[j] += freq[c]
    return [group[c] for c in codes], blocks


def codes_for_pairs(held, design):
    by = held.groupby(LEVEL).code.agg(frozenset).to_dict()
    return [
        frozenset.union(*(by[k, h] for k in (r.a, r.b) for h in (r.low, r.high)))
        for r in design.itertuples()
    ]


def partition(dev, pairs, training, held):
    if set(training.key) & set(held.key) or set(dev.key) != set(training.key):
        raise ValueError("Wrong parents")
    codes = codes_for_pairs(held, pairs)
    assignment, blocks = groups(codes)
    source = {k: set(t.rna_plate) for k, t in training.groupby("source")}
    overlap = {}
    for part, t in held.groupby("source"):
        lookup = t.groupby(LEVEL).rna_plate.agg(frozenset).to_dict()
        overlap[part] = [
            sum(
                bool(lookup[k, p] & source[part])
                for k in (r.a, r.b)
                for p in (r.low, r.high)
            )
            for r in pairs.itertuples()
        ]
    log = pairs.assign(
        block=assignment,
        prefixes=["|".join(sorted(v)) for v in codes],
        **{f"{k}_overlap": v for k, v in overlap.items()},
    )
    mask = dev.copy()
    summary = []
    for j, taken in enumerate(blocks):
        rows = log[log.block.eq(j)]
        skip = training.loc[training.code.isin(taken), LEVEL].drop_duplicates()
        valid = ~pd.MultiIndex.from_frame(dev[LEVEL]).isin(
            pd.MultiIndex.from_frame(skip)
        )
        mask[str(j)] = valid
        kept = dev[valid]
        seen = training.merge(kept[LEVEL], on=LEVEL, validate="m:1")
        if (
            set(seen.code) & taken
            or set(kept.fold) != set(range(5))
            or len(seen) < 2 * len(kept)
            or not taken == frozenset.union(*[codes[k] for k in rows.index])
        ):
            raise ValueError("Exclusion failed")
        summary.append(
            {
                "block": j,
                "comparisons": len(rows),
                "held_codes": len(taken),
                "training_codes": seen.code.nunique(),
                "rows": len(kept),
                "drugs": kept.key.nunique(),
                "families": kept.family.nunique(),
                "overlap": len(set(seen.code) & taken),
                "prefixes": "|".join(sorted(taken)),
            }
        )
    return log, mask, pd.DataFrame(summary)


def run(d, check):
    dev, test, pairs = rosters(d)
    train = plate_table(d, dev, [ff.OUT, ei.OUT], "wider_plates")
    held = plate_table(d, test, [hr.OUT], "individual_wells")
    log, mask, stats = partition(dev, pairs, train, held)
    for name, t in [("pairs", log), ("masks", mask), ("support", stats)]:
        publish(OUT / d / (name + ".csv"), t, check)
    print(
        d,
        len(log),
        "pairs",
        log.target_overlap.eq(4).sum(),
        "shared on all four target amounts",
        log.other_overlap.eq(4).sum(),
        "on all four reference amounts",
        stats.rows.min(),
        stats.rows.max(),
        "training rows per block",
    )
    return log, mask


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    for d in PINS:
        run(d, args.check)
