"""Test a first miss against other plates at the exact level, with no imputation."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from audit import read_plates
from common import HERE, PINS, load, publish, same, scope
from coverage_inputs import UPPER
from order import build

OUT = HERE / "single_plate"
LEV = ["key", "pert_dose"]
PLATE = [*LEV, "rna_plate"]
VALID = {"consistent", "supported by earlier structure"}
FIRST = "first two after miss"
ALT = "any two after miss"
ALERT = "either profile"
MODES = ["direct", "separate", ALERT]


def jobs(d):
    root = scope(d)
    raw = load(root / "quality/wells.csv.gz")
    raw = raw[raw.qc_pass.eq(1)]
    chem = load(HERE / "coverage" / "parents.csv")
    f = load(root / "growth_transfer/families.csv")
    z = load(root / "matched_cells/cohort.csv")
    names = z[z.fold.lt(0)][["key", "name", "family", "free_peak"]].merge(
        f[["key", "inchikey"]], on="key", validate="1:1"
    )
    u = raw.merge(names, on="key", how="left", validate="m:1")
    v = u.merge(
        chem[["pert_id", "inchikey", "decision"]],
        on=["inchikey", "pert_id"],
        how="left",
        validate="m:1",
    )
    if (
        v.decision.isna().any()
        or not v.sample_id.is_unique
        or len(v) != len(raw)
        or v.groupby("rna_plate").project_code.nunique().max() != 1
    ):
        raise ValueError("Unmatched drug or plate")
    valid = v.decision.isin(VALID).groupby([v.key, v.pert_dose]).transform("all")
    use = (
        (v.pert_dose.le(v.free_peak) | v.pert_dose.eq(UPPER))
        & v.pert_dose.le(UPPER)
        & valid
    )
    keep = v[use].copy()
    keep["in_range"] = keep.pert_dose.le(keep.free_peak)
    need = keep[
        PLATE + ["family", "name", "project_code", "in_range", "free_peak"]
    ].drop_duplicates()
    counts = need.groupby(LEV).rna_plate.nunique()
    q = load(root / "individual_wells/levels.csv.gz", usecols=[*LEV, "role", "plates"])
    ref = q[q.role.eq("listed")].set_index(LEV).plates
    if not counts.eq(ref.reindex(counts.index)).all() or need.duplicated(PLATE).any():
        raise ValueError("Plate count mismatch")
    return need[need.groupby(LEV).rna_plate.transform("size").ge(2)]


def samples(d, cache, check):
    t = jobs(d)
    fields = [*PLATE, "rank", "direct", "separate", "rest_direct", "rest_separate"]
    name = OUT / d / "plates.csv.gz"
    if cache:
        a = build(d, cache)
        b = t.merge(a[fields], on=PLATE, validate="1:1")
        b = b.sort_values([*LEV, "rank", "rna_plate"], ignore_index=True)
        # Use a canonical gzip header like the other research tables.
        import gzip

        enc = gzip.compress(
            b.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode(),
            mtime=0,
        )
        if check:
            if (name).read_bytes() != enc:
                raise ValueError("Raw data replay")
        else:
            name.parent.mkdir(exist_ok=True, parents=True)
            name.write_bytes(enc)
    x = load(name)
    pd.testing.assert_frame_equal(
        t.sort_values(PLATE, ignore_index=True),
        x[t.columns].sort_values(PLATE, ignore_index=True),
        check_exact=True,
    )
    if not np.isfinite(x[fields[-4:]]).all().all():
        raise ValueError("Missing readings")
    return x


def withheld(a, b, projects):
    # a and b are boolean matrices [view, plate]. Never combine positives
    # from different views to create a pair.
    n = len(projects)
    if (
        n < 2
        or a.ndim != 2
        or a.shape != b.shape
        or a.shape[1] != n
        or a.dtype != bool
        or b.dtype != bool
    ):
        raise ValueError("Invalid plates")
    misses = ~a.any(axis=0)
    first_miss = bool(misses[0])
    other = np.flatnonzero(projects != projects[0])

    def two(indices):
        return bool(a[:, indices].sum(axis=1).max() >= 2)

    def warning(indices):
        return bool(first_miss and two(indices)) if len(indices) >= 2 else None

    alt = warning(np.arange(1, n))
    changed = bool(misses.any() and two(np.arange(n))) if n >= 3 else None
    # When an actual miss is removed from the set it cannot reduce the count of positives.
    return {
        "plates": n,
        "first_miss": first_miss,
        "remaining_positive": bool(b[:, 0].any()),
        "any_later_positive": bool(a[:, 1:].any()),
        "two_available": n >= 3,
        FIRST: warning(np.arange(1, min(3, n))),
        ALT: alt,
        "miss_can_hide_pair": changed,
        "possible_first_misses": int(misses.sum()),
        "other_project_plates": len(other),
        "outside_pair": warning(other[:2]),
        "any_outside_pair": warning(other),
        "outside_projects": len(set(projects[other])),
    }


def hide(d, s, cut, measured):
    rows = []
    for (key, u), x in s.groupby(LEV):
        q = measured[key, u]
        v = x.sort_values(["rank", "rna_plate"]).reset_index(drop=True)
        if len(v) != q["n"] or not v.rna_plate.is_unique:
            raise ValueError("Missing plate")
        same(
            v.loc[0, ["direct", "separate", "rest_direct", "rest_separate"]].to_numpy(
                dtype=float
            ),
            [q["first"], q["first_pg"], q["later_direct"], q["later_separate"]],
        )
        levels = np.array([cut.direct, cut.separate])[:, None]
        a = v[["direct", "separate"]].to_numpy().T > levels
        b = v[["rest_direct", "rest_separate"]].to_numpy().T > levels
        if a[0].sum() != q["hits"] or a[1].sum() != q["pg_hits"]:
            raise ValueError("Hit drift")
        for view, ix in zip(MODES, [[0], [1], [0, 1]], strict=True):
            result = withheld(a[ix], b[ix], v.project_code.to_numpy())
            rows.append(
                {
                    "disease": d,
                    "key": key,
                    "name": v.name.iat[0],
                    "family": v.family.iat[0],
                    "pert_dose": u,
                    "in_range": v.in_range.iat[0],
                    "ten": u == UPPER,
                    "view": view,
                    "project": v.project_code.iat[0],
                    **result,
                }
            )
    return pd.DataFrame(rows)


def summary(t):
    rows = []
    for view, x in t.groupby("view"):
        for label, z in [("within estimate", x[x.in_range]), ("10 uM", x[x.ten])]:
            for subset, keep, field in [
                ("pooled", np.ones(len(z), dtype=bool), "remaining_positive"),
                ("first two", z.two_available, FIRST),
                ("any two", z.two_available, ALT),
                ("other project", z.other_project_plates.ge(2), "outside_pair"),
            ]:
                all_rows = z[keep].copy()
                w = all_rows[all_rows.first_miss].copy()
                if w[field].isna().any():
                    raise ValueError("Unknown follow-up")
                count = w[field].astype(int)
                success = w[count.eq(1)]
                rate = count.groupby(w.family).mean()
                rows.append(
                    {
                        "disease": x.disease.iloc[0],
                        "sample": label,
                        "view": view,
                        "test": subset,
                        "levels": len(all_rows),
                        "drugs": all_rows.key.nunique(),
                        "families": all_rows.family.nunique(),
                        "first_misses": len(w),
                        "miss_drugs": w.key.nunique(),
                        "miss_families": len(rate),
                        "later_positive": int(count.sum()),
                        "any_individual_positive": int(w.any_later_positive.sum()),
                        "positive_drugs": success.key.nunique(),
                        "positive_families": success.family.nunique(),
                        "family_mean": rate.mean(),
                        "any_order": int(all_rows.miss_can_hide_pair.eq(True).sum())
                        if subset == "any two"
                        else None,
                    }
                )
    return pd.DataFrame(rows)


def eligible(other, family, amount):
    z = other[other.pert_dose.eq(amount) & other.family.ne(family) & other.in_range]
    if z.view.nunique() > 1 or not z.key.is_unique:
        raise ValueError("Comparators")
    miss = z[z.first_miss]
    return {
        "two_families": z.family.nunique(),
        "three_families": z[z.two_available].family.nunique(),
        "other_project_families": z[z.other_project_plates.ge(2)].family.nunique(),
        "miss_families": miss.family.nunique(),
        "miss_with_two_families": miss[miss.two_available].family.nunique(),
        "miss_outside_families": miss[miss.other_project_plates.ge(2)].family.nunique(),
        "later_pooled_families": miss[miss.remaining_positive].family.nunique(),
        "later_any_two_families": miss[miss[ALT].eq(True)].family.nunique(),
    }


def lone(d, t):
    f = load(scope(d) / "growth_transfer/families.csv").set_index("key")
    retained = load(HERE / d / "reuse_levels.csv")
    earlier = load(HERE / d / "reuse.csv")
    n = retained.groupby("key").plates.max()
    not_repeated = set(n[n.eq(1)].index)
    lookup = earlier.set_index("key")
    x = retained[retained.key.isin(not_repeated) & retained.retained].copy()
    if (
        set(x.key) != not_repeated
        or not x.plates.eq(1).all()
        or x.duplicated(["key", "level_uM"]).any()
    ):
        raise ValueError("Wrong single readings")
    out = []
    for r in x.itertuples():
        g = f.loc[r.key]
        if g["name"] != r.name or r.level_uM > r.limit_uM:
            raise ValueError("Identity or level")
        flags = [r.direct_first > r.direct_cut, r.particle_first > r.particle_cut]
        for view, hit in zip(MODES, [*flags, any(flags)], strict=True):
            out.append(
                {
                    "disease": d,
                    "key": r.key,
                    "name": r.name,
                    "family": g.family,
                    "view": view,
                    "level_uM": r.level_uM,
                    "estimate_uM": r.limit_uM,
                    "first_positive": hit,
                    "earlier_miss": lookup.loc[r.key, "already_missed"],
                    **eligible(t[t.view.eq(view)], g.family, r.level_uM),
                }
            )
    frame = pd.DataFrame(
        out,
        columns=[
            "disease",
            "key",
            "name",
            "family",
            "view",
            "level_uM",
            "estimate_uM",
            "first_positive",
            "earlier_miss",
            "two_families",
            "three_families",
            "other_project_families",
            "miss_families",
            "miss_with_two_families",
            "miss_outside_families",
            "later_pooled_families",
            "later_any_two_families",
        ],
    )
    return frame, not_repeated, set(n[n.ge(2)].index)


def bounds(d, one, two):
    x = load(HERE / "gaps.csv")
    g = x[x.disease.eq(d)][["disease", "key", "name", "missing", "minimum", "lab"]]
    e = load(HERE / d / "reuse.csv")
    h = g.merge(e, on=["key", "name", "disease"], validate="1:1", how="left")
    h["stage"] = np.select(
        [
            h.key.isin(two),
            h.key.isin(one),
            h.missing.eq("Add two levels"),
            h.missing.eq("Check drug identity"),
            h.missing.eq("Verify exposure"),
        ],
        ["one repeat", "single plates", "no level", "identity", "exposure"],
        default="unexpected",
    )
    if (
        h.stage.eq("unexpected").any()
        or h.observed_levels.notna().sum() != len(e)
        or len(h) != len(g)
        or h[h.observed_levels.notna()].full_records.sum() != h.minimum.sum()
    ):
        raise ValueError("Reconcile gap counts")
    for status, amount in [
        ("already_missed", "maximum"),
        ("required_repeat_miss", "cautious_maximum"),
        ("all_levels_repeat_miss", "all_repeats_maximum"),
    ]:
        have = h[h.observed_levels.notna()]
        expected = np.where(have[status].to_numpy(dtype=bool), 0, have.full_records)
        if not np.array_equal(expected, have[amount]):
            raise ValueError("Saved readings changed")
    return h


def groups(d, p, cut):
    """Additional sensitivity, retaining the reported cell label and plate position."""
    labels = load(scope(d) / "solvent_repeats/included.csv.gz")
    raw = p.merge(
        labels[PLATE + ["cell_mfc_name", "group", "hit"]], on=PLATE, validate="1:1"
    )
    if (
        len(raw) != len(p)
        or raw.cell_mfc_name.isna().any()
        or not raw.hit.equals(raw.direct.gt(cut.direct))
    ):
        raise ValueError("Cell identities changed")
    rows = []
    for (key, u), v in (
        raw[raw.in_range].sort_values([*LEV, "rank", "rna_plate"]).groupby(LEV)
    ):
        q = v.iloc[0]
        after = v.iloc[1:]
        same = after[after.cell_mfc_name.eq(q.cell_mfc_name)]
        same_group = same[same.group.eq(q["group"])]
        pos = after[after.hit]
        hits = pos.groupby("cell_mfc_name").size()
        groups = pos.groupby("group").size()
        rows.append(
            {
                "disease": d,
                "key": key,
                "name": q["name"],
                "family": q.family,
                "amount": u,
                "first_group": q.cell_mfc_name,
                "first_plate": q.rna_plate,
                "first_miss": not q.hit,
                "plates": len(v),
                "later_hits": len(pos),
                "later_positive_labels": " | ".join(sorted(pos.cell_mfc_name)),
                "same_label_plates": len(same),
                "same_label_hits": same.hit.sum(),
                "same_group_plates": len(same_group),
                "same_group_hits": same_group.hit.sum(),
                "two_in_one_label": hits.ge(2).any(),
                "two_in_one_group": groups.ge(2).any(),
                "two_in_first_label": same.hit.sum() >= 2,
                "two_in_first_group": same_group.hit.sum() >= 2,
                "different_project_hits": pos.project_code.ne(q.project_code).sum(),
            }
        )
    return pd.DataFrame(rows)


def run(d, cache, check):
    p = samples(d, cache, check)
    cut, known, _ = read_plates(scope(d))
    t = hide(d, p, cut, known)
    a = summary(t)
    cells = groups(d, p, cut)
    publish(OUT / d / "groups.csv", cells, check)
    l, one, two = lone(d, t)
    r = bounds(d, one, two)
    for name, x in [("levels", t), ("summary", a), ("single", l), ("gaps", r)]:
        publish(OUT / d / (name + ".csv"), x, check)
    print(d, "verified", len(p), len(one), len(two), len(r))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--cache", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    run(args.disease, args.cache, args.check)
