"""Coverage sensitivity. Select exact matches by metadata before accessing response values."""

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd

from common import HERE, MISSING, PINS, load, publish, scope

OUT = HERE / "coverage"
CELLS = {"copd": "A549", "osteo": "THP1", "alz": "NPC"}
FIXED = "CEGS"
PANEL = "additional"
UNRESOLVED = "gap"
LIMIT = 1.25
UPPER = 10.0
OLD_IDS = "b7091da8558e70a021cf6fe737ab8248a5393d76ed6d47ba74c81802e8e8819d"
GROUP = ["key", "pert_dose", "line"]
LIST = ["key", "name", "family", "fold", "free_peak", "lab"]


def digest(values):
    return hashlib.sha256("\n".join(values).encode()).hexdigest()


def read_full(cache, instinfo, *, development=False, parents=593, expected=OLD_IDS):
    # Extract the public compound instances for the study families at 24 hours.
    sys.path.insert(0, str(scope("copd") / "matched_cells"))
    from fetch import catalogue, check

    ids = set()
    for d in PINS:
        h = scope(d)
        f = load(h / "growth_transfer/families.csv")
        z = load(h / "matched_cells/cohort.csv")
        panel = z[z.fold.ge(0)] if development else z[z.fold.lt(0)]
        ids.update(f.loc[f.key.isin(panel.key), "inchikey"])
    lookup = catalogue.library()
    lookup = lookup[lookup.key.isin(ids)][["pert_id", "key"]].rename(
        columns={"key": "inchikey"}
    )
    if len(ids) != parents or set(lookup.inchikey) != ids:
        raise ValueError("Parents changed")
    check(instinfo)
    cols = [
        "pert_id",
        "cell_iname",
        "pert_time",
        "pert_time_unit",
        "pert_dose",
        "pert_dose_unit",
        "pert_type",
        "qc_pass",
        "project_code",
        "rna_plate",
        "rna_well",
        "sample_id",
    ]
    tables = []
    for a in pd.read_csv(
        instinfo,
        dtype=str,
        keep_default_na=False,
        sep="\t",
        chunksize=150000,
        usecols=cols,
    ):
        a = a[a.pert_id.isin(lookup.pert_id)]
        dose = pd.to_numeric(a.pert_dose, errors="coerce")
        t = a[
            a.pert_type.eq("trt_cp")
            & a.pert_dose_unit.eq("uM")
            & pd.to_numeric(a.pert_time, errors="coerce").eq(24)
            & a.pert_time_unit.eq("h")
            & a.qc_pass.eq("1")
            & dose.gt(0)
        ].copy()
        t["pert_dose"] = dose.loc[t.index]
        tables.append(t)
    f = (
        pd.concat(tables, ignore_index=True)
        .merge(lookup, on="pert_id", validate="m:1")
        .sort_values("sample_id")
    )
    if digest(f.sample_id) != expected or not f.sample_id.is_unique:
        raise ValueError("Changed LINCS roster")
    cache.mkdir(exist_ok=True, parents=True)
    f.to_parquet(cache / "all.parquet")


def materials(a, lincs, legacy, check):
    sys.path.insert(0, str(scope("copd") / "matched_cells"))
    from materials_audit import VALID, cell_ids, parents

    if not a.sample_id.is_unique or digest(a.sample_id) != OLD_IDS:
        raise ValueError("Incorrect samples")
    if (
        a.groupby(["rna_plate", "rna_well"])[["inchikey", "pert_dose", "cell_iname"]]
        .nunique()
        .max()
        .max()
        > 1
        or a.groupby("rna_plate").project_code.nunique().max() > 1
    ):
        raise ValueError("Mixed well or plate")
    mat = parents(a, lincs, legacy)
    publish(OUT / "parents.csv", mat, check)
    a = a.copy()
    a["hold"] = ~a.pert_id.map(mat.set_index("pert_id").decision).isin(VALID)
    a["line"] = a.cell_iname.map(cell_ids(lincs))
    if a.line.isna().any():
        raise ValueError("Cell identity")
    a["blocked"] = a.groupby(["inchikey", "pert_dose", "line"]).hold.transform("max")
    # No expression or target response is read.
    return a


def choose(doses, cap, levels=None):
    if pd.isna(cap) or cap <= 0:
        return
    good = {
        k: v
        for k, v in doses.items()
        if k <= min(cap, UPPER) and (levels is None or k in levels)
    }
    # Three or more, then two, then one. Prefer the original range within tier.
    ways = []
    for hi, upper in good.items():
        for lo, lower in good.items():
            other = lower & upper
            if lo * 2 <= hi and other:
                ways.append((min(3, len(other)), hi <= LIMIT, hi, lo, sorted(other)))
    if ways:
        tier, within, high, low, lines = max(ways)
        return {
            "low": low,
            "high": high,
            "lines": "|".join(lines),
            "n": len(lines),
            "above_old_limit": not within,
            "tier": tier,
        }


def cases(row, refs, levels, old_keys, before, exact):
    # Separate measured target pairs and gaps that have only other-cell inputs.
    args = []
    if row.key not in old_keys:
        args.append((PANEL, choose(refs, row.free_peak, levels)))
    if row.lab == MISSING and row.key not in before:
        args.append((UNRESOLVED, choose(refs, row.free_peak)))
    if exact:
        common = refs.get(3.1, set()) & refs.get(6.3, set())
        if {"HIMG001", "HIMG002"} <= common and {3.1, 6.3} <= levels:
            args.append(
                (
                    FIXED,
                    {
                        "low": 3.1,
                        "high": 6.3,
                        "lines": "HIMG001|HIMG002",
                        "n": 2,
                        "tier": 2,
                        "above_old_limit": True,
                    },
                )
            )
    return [(tag, opts) for tag, opts in args if opts]


def records(d, full):
    root = scope(d)
    f = load(root / "growth_transfer/families.csv")
    z = load(root / "matched_cells/cohort.csv")
    old = load(HERE / d / "response/features.csv")
    h = z.loc[z.fold.lt(0), LIST].copy()
    pk = h.merge(f[["key", "inchikey"]], on="key", validate="1:1")
    if (
        not h.key.is_unique
        or len(h) != len(pk)
        or set(h.family) & set(old[old.panel.eq("development")].family)
    ):
        raise ValueError("Family split")
    x = full.merge(pk[["key", "inchikey"]], on="inchikey", validate="m:1")
    own = x.line.eq(CELLS[d])
    x["source"] = ~own & ~x.rna_plate.isin(full[full.line.eq(CELLS[d])].rna_plate)
    if d == "alz":
        x["source"] &= x.line.ne("NEU")
    avail = x[x.source & ~x.blocked]
    if not set(avail.rna_plate).isdisjoint(x[own].rna_plate):
        raise ValueError("Plate leakage")
    q = load(
        root / "individual_wells/levels.csv.gz",
        usecols=["role", "key", "pert_dose", "plates"],
    )
    q = q[q.role.eq("listed") & q.plates.ge(2)]
    y = (
        x[own & ~x.blocked]
        .groupby(["key", "pert_dose"])
        .rna_plate.nunique()
        .rename("actual")
    )
    t = q.merge(y, on=["key", "pert_dose"], how="left", validate="1:1")
    t = t[t.plates.eq(t.actual)]
    targ = t.groupby("key").pert_dose.apply(set).to_dict()
    counts = avail.groupby(GROUP).rna_plate.nunique().rename("count").reset_index()
    quick = {}
    for r in counts[counts["count"].ge(2)].itertuples():
        quick.setdefault(r.key, {}).setdefault(r.pert_dose, set()).add(r.line)
    old_keys = set(old[old.panel.eq("in range")].key)
    before = set(old[old.panel.eq("missing")].key)
    plan = []
    for row in pk.itertuples(index=False):
        ids = cases(
            row,
            quick.get(row.key, {}),
            targ.get(row.key, set()),
            old_keys,
            before,
            d == "alz",
        )
        for tag, spec in ids:
            plan.append({"disease": d, "panel": tag, **row._asdict(), **spec})
    plans = pd.DataFrame(plan).sort_values(["panel", "key"], ignore_index=True)
    if plans.duplicated(["panel", "key"]).any():
        raise ValueError("Two samples per drug")
    by = plans.assign(line=plans.lines.str.split("|", regex=False)).explode("line")
    request = pd.concat([by.assign(pert_dose=by[amount]) for amount in ["low", "high"]])
    ref = request[["panel", *GROUP]].merge(avail, on=GROUP, validate="m:m")
    allpairs = pd.concat(
        [plans.assign(pert_dose=plans[amount]) for amount in ["low", "high"]]
    )
    target = allpairs[["panel", "key", "pert_dose"]].merge(
        x[own & ~x.blocked], on=["key", "pert_dose"]
    )
    if (
        not ref.groupby(["panel", *GROUP]).rna_plate.nunique().ge(2).all()
        or ref.groupby(["panel", *GROUP]).ngroups != 2 * plans.n.sum()
    ):
        raise ValueError("Missing reference plate")
    if len(set(target.sample_id) & set(ref.sample_id)) or set(ref.line) & {CELLS[d]}:
        raise ValueError("Target cells")
    if d == "alz" and (
        not ref[ref.panel.eq(FIXED)].project_code.eq(FIXED).all()
        or not target[target.panel.eq(FIXED)].project_code.eq(FIXED).all()
    ):
        raise ValueError("CEGS changed")
    extras = []
    for p in plans.itertuples():
        rr = ref[(ref.key == p.key) & (ref.panel == p.panel)]
        tt = target[(target.key == p.key) & (target.panel == p.panel)]
        cover = set(tt.project_code)
        wells = set(zip(tt.pert_dose, tt.rna_well))
        if (
            p.panel != UNRESOLVED
            and tt.groupby("pert_dose").rna_plate.nunique().ge(2).sum() != 2
        ):
            raise ValueError("Target plates")
        extras.append(
            {
                "available_low": tt[tt.pert_dose.eq(p.low)].rna_plate.nunique(),
                "available_high": tt[tt.pert_dose.eq(p.high)].rna_plate.nunique(),
                "shared_project": bool(set(rr.project_code) & cover),
                "shared_position": bool(wells & set(zip(rr.pert_dose, rr.rna_well))),
                "projects": "|".join(sorted(set(rr.project_code))),
                "within": bool(p.free_peak >= p.high),
            }
        )
    stamp = pd.concat([plans, pd.DataFrame(extras)], axis=1)
    columns = [
        "panel",
        "key",
        "line",
        "pert_dose",
        "sample_id",
        "project_code",
        "rna_plate",
        "rna_well",
        "pert_id",
    ]
    return stamp, ref[columns].sort_values(["panel", "sample_id"], ignore_index=True)


def inventory(cache, lincs, legacy, check):
    df = pd.read_parquet(cache / "all.parquet")
    full = materials(df, lincs, legacy, check)
    refs = []
    rosters = []
    for d in PINS:
        p, r = records(d, full)
        rosters.append(p)
        r.insert(0, "disease", d)
        refs.append(r)
    jobs = pd.concat(rosters, ignore_index=True)
    extra = pd.concat(refs, ignore_index=True)
    if extra.duplicated(["disease", "panel", "sample_id"]).any():
        raise ValueError("Duplicate inputs")
    publish(OUT / "design.csv", jobs, check)
    publish(OUT / "reference_samples.csv", extra, check)
    print(
        jobs.groupby(["disease", "panel", "tier"]).size().to_dict(),
        extra.sample_id.nunique(),
    )


def fetch(cache, lincs, n):
    sys.path.insert(0, str(scope("copd") / "individual_wells"))
    from download import extract
    from roster import check

    check(lincs / "geneinfo_beta.txt")
    g = load(lincs / "geneinfo_beta.txt", sep="\t")
    symbols = load(scope("copd") / "repurpose/contrasts.csv.gz").gene.to_list()
    g = g[g.feature_space.eq("landmark")].set_index("gene_symbol").loc[symbols]
    identifiers = g.gene_id.astype(str).to_list()
    if len(identifiers) != 978 or len(set(identifiers)) != 978:
        raise ValueError("Landmark genes")
    wanted = sorted(load(OUT / "reference_samples.csv").sample_id.unique())
    extract(cache, "instances", wanted, symbols, identifiers, n)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("lincs", type=Path)
    p.add_argument("legacy", type=Path)
    p.add_argument("--instinfo", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--workers", type=int, default=0)
    args = p.parse_args()
    # Identity and matrix modules use different roster.py files. Use
    # separate CLI modes to keep their import paths isolated.
    if args.instinfo:
        read_full(args.cache, args.instinfo)
    elif args.workers:
        fetch(args.cache, args.lincs, args.workers)
    else:
        inventory(args.cache, args.lincs, args.legacy, args.check)
