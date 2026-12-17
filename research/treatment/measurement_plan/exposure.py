"""Keep group-specific human peaks separate from the original 710 decisions."""

import argparse

import numpy as np
import pandas as pd

from audit import read_plates
from common import HERE, KEYS, PINS, fingerprint, load, publish, same, scope

CARG = "CHEMBL1201780"
VSM = "CHEMBL473417"
UME = "CHEMBL1187833"
LABEL = "https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/022562s014lbl.pdf#page=11"
BINDING = "https://ca.gsk.com/media/0zrpqx2p/incruse_ellipta.pdf#page=14"
FACTORS = {"ng/mL": 1, "pg/mL": 0.001}
IDENTITY = ["expected", "posted", "calculated", "parent", "earlier_parent"]


def free_peak(total, unit, mass, fraction):
    if not (
        0 < fraction <= 1
        and mass > 0
        and total > 0
        and np.isfinite([mass, total]).all()
    ):
        raise ValueError("Invalid parent amount, mass or binding fraction")
    return total * FACTORS[unit] / mass * fraction


def amounts(levels, ceiling):
    if not (np.isfinite(ceiling) and ceiling > 0):
        raise ValueError("Missing peak")
    high = max((u for u in levels if 0 < u <= ceiling), default=None)
    low = max(
        (u for u in levels if high is not None and 0 < u <= high / 2), default=None
    )
    return low, high


def exposure_groups(fetch):
    for r in load(HERE / "peaks.csv").itertuples():
        yield {
            "key": CARG,
            "code": r.code,
            "analysis": r.analysis,
            "context": r.context,
            "n": r.n,
            "route": "oral",
            "measure": "mean total peak",
            "value": r.mean_ng_mL,
            "sd": r.sd_ng_mL,
            "unit": "ng/mL",
            "mass_g_mol": 190.16,
            "free_fraction": 1.0,
            "source": r.source,
            "binding": LABEL,
        }
    named = fetch("copd", "human_observations/measured.csv")
    off = fetch("copd", "human_observations/tables_5_6.csv")
    for i, t in enumerate(
        (named[named.measure.eq("peak")], off[off.stage.eq("single")])
    ):
        for j, r in enumerate(t.itertuples(), 1):
            if (i == 0 and (r.key != VSM or r.outcome != 8)) or (
                i == 1 and r.table != 6
            ):
                raise ValueError("Unexpected measurement")
            yield {
                "key": VSM,
                "code": f"V{i + 1}-{j}",
                "analysis": "main",
                "context": f"{r.study} {r.stage} {r.schedule}",
                "n": r.people,
                "route": "oral",
                "measure": "mean free peak",
                "value": r.free_uM,
                "sd": r.sd_free,
                "unit": "µM",
                "source": r.source,
            }
    candidates = fetch("osteo", "free_drug/human.csv")
    linked = fetch("osteo", "free_drug/linked.csv")
    match = linked[linked.key.eq(UME) & linked.match.eq("exact")]
    if len(match) != 1 or match.point.item() != 0.11:
        raise ValueError("No matching fraction")
    for r in candidates[candidates.key.eq(UME)].itertuples():
        if (r.kind, r.route, r.matrix, r.fraction, r.parent_mass) != (
            "total with fraction",
            "INHALATION",
            "plasma",
            0.11,
            428.596,
        ):
            raise ValueError("Umeclidinium evidence changed")
        yield {
            "key": UME,
            "code": r.code,
            "analysis": "main",
            "context": r.group,
            "n": int(r.n),
            "route": "inhaled",
            "measure": r.statistic + " (total)",
            "value": r.value,
            "unit": r.unit,
            "mass_g_mol": r.parent_mass,
            "free_fraction": r.fraction,
            "source": r.source,
            "binding": r.source_binding,
        }
    extra = fetch("osteo", "reframe/exposure_sources.csv")
    for i, r in enumerate(extra[extra.key.eq(UME)].itertuples(), 1):
        if (r.matrix, r.summary, r.mass_g_mol) != ("plasma", "mean", 428.596):
            raise ValueError("PMDA source changed")
        yield {
            "key": UME,
            "code": f"JP{i}",
            "analysis": "sensitivity",
            "context": r.context,
            "n": int(r.people),
            "route": "inhaled",
            "measure": "mean total peak",
            "value": r.source_value,
            "unit": r.unit,
            "mass_g_mol": r.mass_g_mol,
            "free_fraction": 0.11,
            "source": r.source,
            "binding": BINDING,
        }


def groups(fetch):
    df = pd.DataFrame(exposure_groups(fetch))
    if df.code.duplicated().any() or df.groupby("key").size().to_dict() != {
        CARG: 8,
        VSM: 12,
        UME: 8,
    }:
        raise ValueError("Count each group or time point only once")
    df["free_uM"] = [
        r.value
        if r.measure == "mean free peak" and r.unit == "µM"
        else free_peak(r.value, r.unit, r.mass_g_mol, r.free_fraction)
        for r in df.itertuples()
    ]
    df["peak_basis"] = np.where(df.key.eq(VSM), "measured free", "estimated from total")
    df["matrix"] = "plasma"
    return df


def find_eligible(g, fetch):
    blood = g[g.missing.eq("Verify exposure")]
    if (len(blood), blood.key.nunique()) != (152, 93):
        raise ValueError("Historical holds changed")
    masks = []
    for d in PINS:
        h = fetch(d, "human_observations/summary.csv")
        e = fetch(d, "free_drug/groups.csv")
        measured = set(h[h.peak_summaries.gt(0)].key)
        calculated = set(
            e[e.kind.eq("total with fraction") & e.basis.eq("reference estimate")].key
        )
        masks.append(
            blood.disease.eq(d) & blood.key.isin(measured | calculated | {CARG})
        )
    subset = blood[np.logical_or.reduce(masks)].copy()
    if (
        set(subset[KEYS].itertuples(index=False, name=None))
        != {(d, k) for d in ["copd", "osteo"] for k in (CARG, VSM)} | {("osteo", UME)}
        or len(subset) != 5
    ):
        raise ValueError("Review changed eligible drugs")
    return subset


def outcome(items, cut, view):
    if not items:
        return "no pair"
    first, later, threshold = (
        ("first", "later_direct", cut.direct)
        if view == "direct"
        else ("first_pg", "later_separate", cut.separate)
    )
    scores = [r[k] for r in items for k in (first, later) if pd.notna(r[k])]
    if any(s <= threshold for s in scores):
        return "miss"
    return "pass" if len(scores) == 4 else "incomplete"


def match(row, plate_index, cut, drug):
    low, high = amounts(plate_index, row.free_uM)
    ids = [low, high] if low is not None else []
    items = [plate_index[u] for u in ids]
    result = dict(
        disease=drug.disease,
        name=drug.name,
        inchikey=drug.inchikey,
        **row._asdict(),
        smallest_lab_uM=min(plate_index),
        low_uM=low,
        high_uM=high,
        levels_in_range=sum(u <= row.free_uM for u in plate_index),
        pair=len(items) == 2,
        direct=outcome(items, cut, "direct"),
        particle=outcome(items, cut, "particle"),
        low_plates=items[0]["n"] if items else None,
        high_plates=items[1]["n"] if items else None,
        repeats_missing=sum(r["n"] == 1 for r in items) if items else None,
    )
    return result


def summary(r, table):
    main = table[table.analysis.eq("main")]
    fit = main[main.pair]
    distinct = fit.drop_duplicates(["low_uM", "high_uM"])
    seen = {
        getattr(x, p + "_uM"): getattr(x, p + "_plates")
        for x in distinct.itertuples()
        for p in ["low", "high"]
    }
    need = sum(n == 1 for n in seen.values())
    both = fit.direct.eq("miss") & fit.particle.eq("miss")
    details = {
        (CARG, "copd"): (
            "Both levels missed. Two repeats are missing.",
            "Each lab level had only one plate. Both oral formulations covered the same levels. Repeats would complete the record, but could not undo those misses.",
        ),
        (CARG, "osteo"): (
            "Both levels missed. One repeat is missing.",
            "Only the lower level had a repeat. Both oral formulations covered the same levels. A repeat at the higher level could not undo the earlier miss.",
        ),
        (VSM, "copd"): (
            "All four pairs missed, including repeats.",
            "Eight of 12 reported peaks covered a pair. All four distinct pairs had repeats at both levels. The other four peaks were too low to check a pair.",
        ),
        (VSM, "osteo"): (
            "Both pairs missed. They share one missing repeat.",
            "Eight of 12 reported peaks covered a pair. The same level in both pairs has only one plate. The other four peaks were too low to check a pair.",
        ),
        (UME, "osteo"): (
            "We would need two lower lab levels.",
            "Even the highest total blood peak after inhalation was below the lowest amount tested. We cannot judge the gene response at those lower amounts.",
        ),
    }
    headline, detail = details[r.key, r.disease]
    return {
        "disease": r.disease,
        "key": r.key,
        "name": r.name,
        "inchikey": r.inchikey,
        "source_review": "new source" if r.key == CARG else "project evidence",
        "primary_peaks": len(main),
        "cover_pair": len(fit),
        "distinct_pairs": len(distinct),
        "repeated_pairs": int(distinct.repeats_missing.eq(0).sum()),
        "both_miss": int(both.sum()),
        "distinct_repeats_missing": need if seen else None,
        "lowest_lab_uM": main.smallest_lab_uM.iloc[0],
        "min_peak_uM": main.free_uM.min(),
        "max_peak_uM": main.free_uM.max(),
        "peak_basis": main.peak_basis.iloc[0],
        "follow_up": headline,
        "still_needed": detail,
    }


def run(check):
    hashes = {}

    def fetch(d, name):
        f = scope(d) / name
        hashes[f"{d}/{name}"] = fingerprint(f)
        return load(f)

    frozen = load(HERE / "gaps.csv")
    active = find_eligible(frozen, fetch)
    peaks = groups(fetch)
    records, updates, lab = [], [], []
    for d, sub in active.groupby("disease"):
        folder = scope(d)
        material = fetch(d, "available_peaks/material.csv")
        expected = fetch(d, "human_observations/vismodegib.csv")
        old = expected[
            expected.measurement.eq("peak")
            & expected.view.eq("wells")
            & expected.factor.eq(1)
        ]
        for basename in ["plates.csv.gz", "levels.csv.gz", "cutoffs.csv"]:
            name = "individual_wells/" + basename
            hashes[f"{d}/{name}"] = fingerprint(folder / name)
        cut, index, _ = read_plates(folder)
        for drug in sub.itertuples():
            m = material[material.key.eq(drug.key)]
            if (
                len(m) != 1
                or not m[IDENTITY].eq(drug.inchikey).all().all()
                or m.decision.item() != "consistent"
            ):
                raise ValueError("Unverified identity")
            eligible = {
                amt: info for (key, amt), info in index.items() if key == drug.key
            }
            results = pd.DataFrame(
                [
                    match(row, eligible, cut, drug)
                    for row in peaks[peaks.key.eq(drug.key)].itertuples(index=False)
                ]
            )
            if drug.key == VSM:
                again = old.set_index("source").loc[results.context]
                for key, target in [
                    ("floor_uM", "free_uM"),
                    ("low_uM", "low_uM"),
                    ("high_uM", "high_uM"),
                    ("people", "n"),
                ]:
                    same(
                        again[key],
                        results[target].where(results.pair)
                        if target == "high_uM"
                        else results[target],
                    )
            if drug.key == UME:
                e = fetch(d, "free_drug/groups.csv")
                ref = e[e.key.eq(UME) & e.basis.eq("reference estimate")].set_index(
                    "code"
                )
                same(
                    ref.low_free_uM, results.set_index("code").loc[ref.index, "free_uM"]
                )
                if (
                    not results.value.mul(0.001)
                    .div(results.mass_g_mol)
                    .lt(min(eligible))
                    .all()
                ):
                    raise ValueError("Check total peaks")
            for amount, x in sorted(eligible.items()):
                lab.append(
                    {
                        "disease": d,
                        "key": drug.key,
                        "name": drug.name,
                        "pert_id": m.pert_id.item(),
                        "amount_uM": amount,
                        "plates": x["n"],
                        "direct_cut": cut.direct,
                        "particle_cut": cut.separate,
                        "direct_first": x["first"],
                        "direct_later": x["later_direct"],
                        "particle_first": x["first_pg"],
                        "particle_later": x["later_separate"],
                        "plates_above_direct": x["hits"],
                        "plates_above_particle": x["pg_hits"],
                        "selected_primary": bool(
                            (
                                (results.low_uM.eq(amount) | results.high_uM.eq(amount))
                                & results.pair
                                & results.analysis.eq("main")
                            ).any()
                        ),
                    }
                )
            updates.append(summary(drug, results))
            records.append(results)
    outcomes = pd.concat(records, ignore_index=True).infer_objects()
    updates = pd.DataFrame(updates)
    lab = pd.DataFrame(lab)
    if not (
        outcomes.loc[outcomes.pair, ["direct", "particle"]].eq("miss").all().all()
        and lab[["plates_above_direct", "plates_above_particle"]].eq(0).all().all()
    ):
        raise ValueError("Review any signals before publication")
    totals = (
        updates[
            [
                "primary_peaks",
                "cover_pair",
                "distinct_pairs",
                "repeated_pairs",
                "distinct_repeats_missing",
            ]
        ]
        .sum()
        .tolist()
    )
    if totals != [32, 20, 8, 4, 4] or len(outcomes) != 48 or len(lab) != 43:
        raise ValueError(f"Changed summary {totals}/{len(outcomes)}/{len(lab)}")
    publish("exposure_inputs.json", hashes, check)
    publish("updates.csv", updates, check)
    publish("peak_checks.csv", outcomes, check)
    publish("lab_levels.csv", lab, check)
    print("5 updated comparisons, 4 with a pair, 0 passed.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
