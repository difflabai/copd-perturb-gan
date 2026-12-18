"""Bound the cost of distrusting single misses at the actual two test levels."""

import argparse

import numpy as np
import pandas as pd

from audit import read_plates
from budget import (
    KEY,
    LATEST,
    Study,
    audit_size,
    choose,
    details,
    enumerate_margin,
    load_study,
    max_common,
    width_fields,
)
from common import HERE, PINS, load, publish, scope

OUT = HERE / "repeat_budget"
PRESETS = ["none", "19 shared", "55 planned", "68 planned"]


def evidence(count, hits):
    if (
        count < 0
        or hits < 0
        or hits > count
        or int(count) != count
        or int(hits) != hits
    ):
        raise ValueError("Plate counts")
    return count - hits >= 2


def archive(d, answers):
    base = scope(d)
    cut, _, raw = read_plates(base)
    q = load(HERE / "concentration" / d / "pending.csv")
    fields = KEY + [
        "name",
        "family",
        "n",
        "new",
        "free_peak",
        "direct_open",
        "warning",
        "under_peak",
    ]
    y = answers.merge(
        q[fields + ["low_plates", "high_plates"]], on=fields, validate="1:1", how="left"
    )
    if (
        len(y) != len(q)
        or not y.key.equals(answers.key)
        or y[["low_plates", "high_plates"]].isna().any().any()
        or not y.disease.eq(d).all()
        or not y.low.lt(y.high).all()
        or y.high.gt(y.free_peak).any()
    ):
        raise ValueError("Earlier questions changed")
    levels = load(HERE / d / "reuse_levels.csv").set_index(["key", "level_uM"])
    if not levels.index.is_unique or not levels.disease.eq(d).all():
        raise ValueError("Earlier study mismatch")
    counts = {}
    for ident, plates in raw[raw.key.isin(y.key)].groupby(["key", "pert_dose"]):
        counts[ident] = (
            len(plates),
            int(plates.direct.gt(cut.direct).sum()),
            int(plates.separate.gt(cut.separate).sum()),
        )
    for pos in ("low", "high"):
        counts_here = []
        for r in y.itertuples():
            ident = (r.key, getattr(r, pos))
            n, hits, pg = counts.get(ident, (0, 0, 0))
            if n != int(getattr(r, pos + "_plates")) or (n > 0) != (
                ident in levels.index
            ):
                raise ValueError("Plate count differs at selected amount")
            if n:
                saved = levels.loc[ident]
                if (
                    n != saved.plates
                    or cut.direct != saved.direct_cut
                    or cut.separate != saved.particle_cut
                    or hits != saved.direct_hits
                    or pg != saved.particle_hits
                    or hits
                    or pg
                    or saved.direct_possible
                    or evidence(n, hits) != saved.repeat_miss
                ):
                    raise ValueError("Audit expected clear misses")
            counts_here.append(hits)
        y[pos + "_hits"] = counts_here
    n = y[["low_plates", "high_plates"]]
    if (
        not y.new.eq(4 - n.clip(upper=2).sum(axis=1)).all()
        or not y.direct_open.eq(n.max(axis=1) == 0).all()
    ):
        raise ValueError("Earlier misses changed")
    y["keep_miss"] = [
        evidence(r.low_plates, r.low_hits) or evidence(r.high_plates, r.high_hits)
        for r in y.itertuples()
    ]
    y["retest"] = ~y.direct_open & ~y.keep_miss
    y["reconsider"] = ~y.keep_miss
    return y


def rerun(s, a):
    v = s.matrix("combined")
    if v.shape != (28, len(a)) or not a.key.equals(s.drugs.key):
        raise ValueError("Mismatched columns")
    t = a.copy()
    t["originally_open"] = a.direct_open
    t["direct_open"] = a.reconsider
    t["original_plan"] = a.combined
    for version in ("original", "response", "matched"):
        t[version] = t.direct_open & v[s.rows.version.eq(version)].any(axis=0)
    t["first_19"] = a.shared
    t["shared"] = t.original & t.response
    t["earlier"] = t.original | t.response
    t["all_three"] = t.shared & t.matched
    t["combined"] = t.earlier | t.matched
    t["eight_methods"] = t.direct_open & v[
        s.rows.version.eq("matched") & s.rows.group.isin(["baseline", "CellGemma"])
    ].any(axis=0)
    t["influence"] = np.abs(v).sum(axis=0) * t.direct_open.astype(int)
    t["affects"] = np.abs(v).sum(axis=0)
    t["earlier_unfilled"] = a.new
    t["new"] = np.where(t.direct_open, 4, 0)
    if not t.combined.eq(a.combined | (a.retest & (t.affects > 0))).all():
        raise ValueError("Missing disagreement")
    return Study(t, s.rows.copy(), s.diff, s.picks)


def ranges(s, again):
    disease = s.drugs.disease.iat[0]
    old, _, _ = details(disease, s)
    rows, _, effects = details(disease, again)
    t = again.drugs
    changed = again.diff * t.retest.to_numpy()
    rows = rows.drop(columns=["after_old_19", "after_old_50", "after_all_three"])
    rows["old_minimum"] = old.minimum
    rows["old_maximum"] = old.maximum
    rows["extra_down"] = np.minimum(changed, 0).sum(axis=1)
    rows["extra_up"] = np.maximum(changed, 0).sum(axis=1)
    rows["could_change"] = rows.extra_up - rows.extra_down
    rows["largest_shift"] = np.maximum(-rows.extra_down, rows.extra_up)
    if (
        not (rows.minimum == rows.old_minimum + rows.extra_down).all()
        or not (rows.maximum == rows.old_maximum + rows.extra_up).all()
        or not (rows.width == old.width + rows.could_change).all()
        or not effects.open.equals(
            effects.key.map(t.set_index("key").reconsider).rename("open")
        )
    ):
        raise ValueError("Effect mismatch")
    return rows, effects


def ceilings(d, s, again):
    results = []
    for tag, view in (("keep all", s), ("require repeat", again)):
        a = view.drugs
        z = view.rows
        for name, groups in (
            ("five and prior", ["baseline", "prior"]),
            ("all latest", ["baseline", "prior", "CellGemma", "ablation"]),
        ):
            use = z.version.eq(LATEST) & z.group.isin(groups)
            sel = z[use]
            for cutoff in (False, True):
                eligible = a.direct_open & (a.under_peak if cutoff else True)
                m = view.diff[use][:, eligible]
                highest = max_common(m)
                if highest != enumerate_margin(m):
                    raise ValueError("Competing outcomes")
                results.append(
                    {
                        "disease": d,
                        "rule": tag,
                        "comparators": name,
                        "require_growth": cutoff,
                        "best_common_gain": highest,
                        "comparisons": len(m),
                        "usable_families": a.family.nunique(),
                        "enough_families": a.family.nunique() >= 30,
                        "extra_warnings": int(
                            (sel.warnings - sel.reference_warnings).max()
                        ),
                        "minimum_growth_difference": int(
                            (sel.growth_fits - sel.reference_growth_fits).min()
                        ),
                    }
                )
    out = pd.DataFrame(results)
    old = load(HERE / "budget/feasibility.csv")
    for r in out[out.rule.eq("keep all")].itertuples():
        v = old[
            old.disease.eq(d)
            & old.comparators.eq(r.comparators)
            & old.scenario.eq("with growth" if r.require_growth else "retain")
        ]
        if len(v) != 1 or v.best_possible.item() != r.best_common_gain:
            raise ValueError("Prior margin")
    return out


def capture(d, again, first55):
    a = again.drugs
    active = np.abs(again.diff) * a.direct_open.to_numpy()
    versions = ["original", "response", "matched"]
    plans = []
    summary = []
    batch1 = a.first_19.to_numpy()
    batch2 = a.key.isin(first55).to_numpy()
    batch3 = a.original_plan.to_numpy()
    if (
        batch2.sum() != len(first55)
        or (batch1 & ~batch2).any()
        or (batch2 & ~batch3).any()
        or (batch3 & ~active.any(axis=0)).any()
    ):
        raise ValueError("Earlier budgets changed")
    adjusted = None
    for title, initial in zip(
        PRESETS, [np.zeros(len(a), bool), batch1, batch2, batch3], strict=True
    ):
        for w in (0, 1):
            use = choose(active, a, w, initial)
            stats = width_fields(active, use)
            if (
                audit_size(active, w, initial) != use.sum()
                or not use[initial].all()
                or stats["widest"] > w
                or (use & ~active.any(axis=0)).any()
                or (w == 0 and not np.array_equal(use, a.combined))
            ):
                raise ValueError("Uncertified plan")
            key = {"disease": d, "include_first": title, "limit": w}
            summary.append(
                dict(
                    **key,
                    tests=int(use.sum()),
                    assumed_done=int(initial.sum()),
                    additional=int((use & ~initial).sum()),
                    maximum_readings=int(use.sum() * 4),
                    maximum_additional=int((use & ~initial).sum() * 4),
                    retests=int((a.retest & use).sum()),
                    growth=int((a.under_peak & use).sum()),
                    warnings=int((a.warning & use).sum()),
                    **stats,
                    before_exact=width_fields(active, initial)["exact"],
                    before_widest=width_fields(active, initial)["widest"],
                )
            )
            for i in np.flatnonzero(use):
                r = a.iloc[i]
                plans.append(
                    dict(
                        **key,
                        key=r.key,
                        name=r["name"],
                        low=r.low,
                        high=r.high,
                        included=bool(initial[i]),
                        retest=r.retest,
                        low_plates=r.low_plates,
                        high_plates=r.high_plates,
                        n=r.n,
                        warning=r.warning,
                        under_peak=r.under_peak,
                        influence=r.influence,
                        **{k: bool(r[k]) for k in versions},
                    )
                )
            if title == "55 planned" and w == 1:
                adjusted = use
    if adjusted is None:
        raise ValueError("Missing extension of the 55 tests")
    a["batch"] = np.select([batch1, batch2, adjusted, a.combined], [1, 2, 3, 4], 0)
    a["starts_in_55"] = batch2
    a["extended"] = adjusted
    return pd.DataFrame(summary), pd.DataFrame(plans)


def assemble():
    batch = load(HERE / "budget/plans.csv")
    v = batch[
        batch.selected
        & batch.objectives.eq("combined")
        & batch.include_first.eq("19 shared")
        & batch.limit.eq(1)
    ]
    items = []
    for d in PINS:
        s = load_study(d)
        a = archive(d, s.drugs)
        new = rerun(s, a)
        ranges_new, changes = ranges(s, new)
        sums, groups = capture(d, new, v[v.disease.eq(d)].key)
        items.append(
            {
                "questions": new.drugs,
                "effects": changes,
                "bounds": ranges_new,
                "coverage": sums,
                "plans": groups,
                "decisions": ceilings(d, s, new),
            }
        )
    data = {k: pd.concat([x[k] for x in items], ignore_index=True) for k in items[0]}
    return data


def run(check):
    data = assemble()
    a = data["questions"]
    main = a[a.combined]
    print(
        "Stages",
        main.groupby(["disease", "batch"]).size().unstack(fill_value=0).to_string(),
    )
    print("Additional questions", main[main.retest].groupby("disease").size().to_dict())
    if (
        len(a) != 162
        or a.original_plan.sum() != 68
        or len(main) != 80
        or a.first_19.sum() != 19
        or a.starts_in_55.sum() != 55
        or main.retest.sum() != 12
        or main[main.retest].under_peak.sum() != 1
    ):
        raise ValueError("Changed counts")
    for name, frame in data.items():
        publish(OUT / (name + ".csv"), frame, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    run(parser.parse_args().check)
