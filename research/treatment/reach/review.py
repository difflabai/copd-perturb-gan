"""Apply concentration, recurrence and independent growth checks to fixed study panels."""

import argparse

import numpy as np
import pandas as pd

from levels import COUNTS, HERE, place, read, save

LIMITS = ("unbound", "third", "triple", "total", "any")
BY = ["study", "key"]


def endpoints():
    # Both doses of each compound share one eligibility/exposure entry.
    t = pd.read_csv(HERE.parent / "feedback/membership.csv", keep_default_na=False)
    full = []
    for d in COUNTS:
        a = read(place(d) / "function/measured.csv", dtype={"id": str, "number": str})
        spec = t[t.study.eq(d)].set_index("inchi", verify_integrity=True).id
        a["key"] = a.inchi.map(spec)
        if (
            a.key.isna().any()
            or a.key.nunique() != len(spec)
            or a.duplicated(["key", "um"]).any()
        ):
            raise ValueError("Wrong assay key")
        fields = ["key", "id", "inchi", "compound", "um", "outcome", "warning"]
        fields.extend(
            c
            for c in (
                "z",
                "alp",
                "mts0",
                "mts14",
                "bound_low_both",
                "n_pass",
                "available",
                "neurons",
            )
            if c in a
        )
        full.append(a[fields].assign(study=d))
    return pd.concat(full, ignore_index=True)


def covered(v, field, limit):
    if limit == "any":
        return pd.Series(True, index=v.index)
    return v[field].le(v[limit]) & v[limit].notna()


def cell(v):
    q = v.copy()
    if q.duplicated([*BY, "um"]).any() or not set(q.outcome) <= {
        "pass",
        "fail",
        "unknown",
    }:
        raise ValueError("Ambiguous functional outcomes")
    q["pass_clear"] = q.outcome.eq("pass") & ~q.warning
    # In the epigenetic library 3 µM is the model anchor only. The article
    # refers to manufacturer-specific concentrations without tabulating them.
    q["prompt_um"] = q.um
    q.loc[q.study.eq("osteo"), "um"] = np.nan
    q["dose_known"] = q.um.notna()
    q["over_free"] = q.um / q.unbound
    rows = []
    for limit in LIMITS:
        mask = covered(q, "um", limit)
        q[limit + "_candidate"] = mask & q.pass_clear
        s = q.assign(
            level=mask & q.dose_known,
            hit=q.pass_clear,
            pass_level=q[limit + "_candidate"],
            alert=q.warning,
        )
        parents = s.groupby(BY).agg(
            level=("level", "max"),
            known=("dose_known", "max"),
            pass_any=("hit", "max"),
            hit=("pass_level", "max"),
            alert=("alert", "max"),
            clinical=("unbound", "first"),
        )
        for study, g in parents.groupby(level="study"):
            rows.append(
                {
                    "study": study,
                    "reference": limit,
                    "parents": len(g),
                    "clinical": g.clinical.notna().sum(),
                    "dose_known": g.known.sum(),
                    "with_level": g.level.sum(),
                    "pass_any": g.pass_any.sum(),
                    "within": g.hit.sum(),
                    "other_warning": (g.hit & g.alert).sum(),
                }
            )
    return q, pd.DataFrame(rows)


def at_levels(t, limit):
    a = t[covered(t, "pert_dose", limit)].copy()
    a = a.sort_values(BY + ["pert_dose"], ascending=[True, True, False])
    if a.duplicated(BY + ["pert_dose"]).any() or not (a.pert_dose > 0).all():
        raise ValueError("Duplicate or invalid concentration")
    a["top"] = a.groupby(BY).pert_dose.transform("max")
    top = a.drop_duplicates(BY)
    low = a[a.pert_dose.le(0.5 * a.top)].drop_duplicates(BY)
    return top, low


def growth_references(t, measured):
    """Select the closest full-identity growth comparison before inspecting its strength."""
    keys = ["key", "pert_dose"]
    z = (
        t[keys]
        .drop_duplicates()
        .merge(measured[["key", "anchor", "panel", "A549", "lines"]], on="key")
    )
    if z.duplicated([*keys, "anchor"]).any():
        raise ValueError("Multiple growth results per anchor")
    z["gap"] = np.maximum(z.anchor / z.pert_dose, z.pert_dose / z.anchor)
    z = z[z.gap.le(2)].sort_values([*keys, "gap", "anchor"]).drop_duplicates(keys)
    p = t.merge(z, on=keys, how="left", validate="m:1")
    lung = p.study.eq("copd")
    flag = p.panel.lt(0.8) | (lung & p.A549.lt(0.8))
    enough = p.panel.notna() & (~lung | p.A549.notna())
    p["growth"] = np.where(flag, "warning", np.where(enough, "clear", "unknown"))
    return p


def response(x, t, measured):
    t = t.merge(x[BY + ["unbound", "third", "triple", "total"]], on=BY, validate="m:1")
    if len(t[BY].drop_duplicates()) != len(x):
        raise ValueError("Missing response")
    t = growth_references(t, measured)
    fields = [
        "pert_dose",
        "observed",
        "score",
        "pass_rna",
        "anchor",
        "gap",
        "panel",
        "A549",
        "lines",
        "growth",
    ]
    rows = []
    results = []
    for limit in LIMITS:
        top, low = at_levels(t, limit)
        q = x.copy()
        for label, f in (("high", top), ("low", low)):
            q = q.merge(
                f[BY + fields].rename(columns={c: label + "_" + c for c in fields}),
                on=BY,
                how="left",
                validate="1:1",
            )
        q["limit"] = limit
        pair = q.high_score.notna() & q.low_score.notna()
        one = q.high_pass_rna.eq("pass")
        q["rna"] = np.where(
            ~pair, "unknown", np.where(one & q.low_pass_rna.eq("pass"), "pass", "fail")
        )
        clear = q.high_growth.eq("clear") & q.low_growth.eq("clear")
        warning = q.high_growth.eq("warning") | q.low_growth.eq("warning")
        q["growth"] = np.where(warning, "warning", np.where(clear, "clear", "unknown"))
        q["check"] = q.rna.eq("pass") & q.growth.eq("clear")
        results.append(q)
        for study, g in q.groupby("study"):
            hit = g.rna.eq("pass")
            rows.append(
                {
                    "study": study,
                    "reference": limit,
                    "parents": len(g),
                    "clinical": g.unbound.notna().sum(),
                    "level": g.high_score.notna().sum(),
                    "hit_high": g.high_pass_rna.eq("pass").sum(),
                    "pair": g.rna.ne("unknown").sum(),
                    "hits": hit.sum(),
                    "growth_unknown": (hit & g.growth.eq("unknown")).sum(),
                    "growth_warning": (hit & g.growth.eq("warning")).sum(),
                    "clear": g.check.sum(),
                }
            )
    return pd.concat(results, ignore_index=True), pd.DataFrame(rows)


def assess(write, which):
    exposure = read(HERE / "exposures.csv.gz", dtype={"key": str})
    if which != "rna":
        t = endpoints()
        q = t.merge(
            exposure[exposure.panel.eq("cell")], on=BY, how="left", validate="m:1"
        )
        if len(q) != 534 or q.status.isna().any():
            raise ValueError("Missing functional panel")
        ledger, counts = cell(q)
        save(HERE / "cell.csv.gz", ledger, write)
        save(HERE / "cell_counts.csv", counts, write)
        save(HERE / "cell_hits.csv", ledger[ledger.pass_clear], write)
        print(counts.to_string(index=False))
    if which != "cell":
        x = exposure[exposure.panel.eq("rna")].copy()
        t = read(HERE / "levels.csv.gz")
        measured = read(HERE / "growth.csv.gz")
        ledger, counts = response(x, t, measured)
        save(HERE / "review.csv.gz", ledger, write)
        save(HERE / "rna_counts.csv", counts, write)
        save(HERE / "rna_hits.csv", ledger[ledger.rna.eq("pass")], write)
        print(counts.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--panel", choices=["cell", "rna", "both"], default="both")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    assess(a.write, a.panel)
