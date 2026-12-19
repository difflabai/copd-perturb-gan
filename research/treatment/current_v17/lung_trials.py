"""Score the frozen whole-lung rankings against the same previously adjudicated studies."""

import argparse

import numpy as np
import pandas as pd
from retrieve import OUTCOMES, allocate, average, leave_out, limits

import lung_data as ld
import lung_drugs as dr
import lung_score as ls

LOCK = "d87feba8348aa70509ec376747385c415c8ec55a"


def annotate(t):
    outcomes = dr.load(dr.BASE / "adjudicated.csv")
    joined = dr.merge(t, outcomes[dr.PARENT + ["outcome"]], dr.PARENT)
    if not joined.outcome.isin(OUTCOMES).all():
        raise ValueError("Unknown outcome")
    return joined


def group(panel, t, subset, methods, k, comparison=dr.RULE):
    y = t.outcome.map(OUTCOMES).to_numpy(float)
    common = {
        "panel": panel,
        "subset": subset,
        "programs": len(t),
        "slots": k,
        "positive": (y == 1).sum(),
        "negative": (y == 0).sum(),
        "missing": np.isnan(y).sum(),
    }
    if len(t) < k:
        return [], [], [], {**common, "evaluable": False}
    rows = []
    details = []
    gains = []
    a = {m: allocate(t[m], t.parent, k) for m in methods}
    a["uniform"] = (np.full(len(t), k / len(t)),) * 2
    ap = {m: average(y, t[m]) for m in methods}
    hard, soft = a[comparison]
    for m, (h, w) in a.items():
        row = {
            **common,
            "rule": m,
            "label": methods.get(m, "Uniform expectation"),
            "ap": ap.get(m, np.nan),
        }
        for tag, selection in (("hard", h), ("ties", w)):
            for key, v in OUTCOMES.items():
                take = np.isnan(y) if key == "unknown" else y == v
                row[tag + "_" + key] = selection[take].sum()
        row["shared"] = h @ hard
        rows.append(row)
        if m != "uniform":
            for j, (_, r) in enumerate(t.iterrows()):
                details.append(
                    {
                        **common,
                        "rule": m,
                        "name": r["name"],
                        "parent": r.parent,
                        "trial": r.trial,
                        "genes": r.genes,
                        "score": r[m],
                        "outcome": r.outcome,
                        "chosen": int(h[j]),
                        "weight": w[j],
                    }
                )
        if m == comparison:
            continue
        lo, hi = limits(y, hard, h)
        l, u = limits(y, soft, w)
        gains.append(
            {
                **common,
                "rule": comparison,
                "vs": m,
                "gain_min": lo,
                "gain_max": hi,
                "tie_min": l,
                "tie_max": u,
                "ap_gain": ap[comparison] - ap.get(m, np.nan),
            }
        )
    lookup = {r["vs"]: r for r in gains}
    controls = [key for key in methods if key != comparison]
    test = {
        "evaluable": True,
        "enough": min(common["positive"], common["negative"]) >= 5,
        "beat_random": lookup["uniform"]["gain_min"] > 1e-10,
        "gain_two": all(lookup[m]["gain_min"] >= 2 for m in controls),
        "higher_yield": all(lookup[m]["tie_min"] > 1e-10 for m in controls),
        "better_ap": all(lookup[m]["ap_gain"] > 1e-10 for m in controls),
        "beat_direct": lookup[dr.COMP]["gain_min"] > 0,
        "beat_earlier": lookup["direct"]["gain_min"] > 0
        and (panel != dr.DRUG or lookup["cell_direct"]["gain_min"] > 0),
    }
    return rows, gains, details, {**common, **test}


def seed_scores(t, z, k):
    y = t.outcome.map(OUTCOMES).to_numpy(float)
    cols = [*dr.LABELS, "cell_direct"]
    out = []
    v = {
        m: z.pivot(index="parent", columns="seed", values=m).loc[t.parent] for m in cols
    }
    for m in cols:
        table = v[m]
        if set(table.columns) != set(dr.SEEDS) or table.isna().any().any():
            raise ValueError("Missing seed")
        np.testing.assert_allclose(table.mean(axis=1), t[m], atol=1e-12, rtol=0)
        both = allocate(t[m], t.parent, k)[0]
        for seed in dr.SEEDS:
            for mode in ("alone", "omit"):
                use = [seed] if mode == "alone" else [s for s in dr.SEEDS if s != seed]
                h, w = allocate(table[use].mean(axis=1), t.parent, k)
                base, bw = allocate(v["cell_direct"][use].mean(axis=1), t.parent, k)
                lo, hi = limits(y, h, base)
                low, high = limits(y, w, bw)
                out.append(
                    {
                        "method": m,
                        "seed": seed,
                        "mode": mode,
                        "hits": h[y == 1].sum(),
                        "missing": h[np.isnan(y)].sum(),
                        "shared_with_joint": h @ both,
                        "lower_vs_original": lo,
                        "upper_vs_original": hi,
                        "tie_min": low,
                        "tie_max": high,
                    }
                )
    return pd.DataFrame(out)


def run(check):
    frames, z = dr.frozen()
    rows = []
    gains = []
    detail = []
    summary = []
    decisions = []
    eligible = dr.load(ls.RESULT / "decision.csv")
    ready = eligible[eligible.method.eq(ls.PRIMARY)].passed.item()
    if type(ready) is not bool:
        raise ValueError("Missing expression checks")
    seeds = seed_scores(annotate(frames[dr.DRUG]), z, dr.SLOTS[dr.DRUG])
    chosen = seeds[seeds.method.eq(dr.RULE) & seeds["mode"].eq("alone")]
    if len(chosen) != len(dr.SEEDS):
        raise ValueError("Wrong seed count")
    for panel, t in frames.items():
        data = annotate(t).rename(columns={"available": "covered"})
        labels = (
            data[["parent", "outcome"]]
            .rename(columns={"parent": "id"})
            .sort_values("id")
        )
        ld.save(
            dr.PLANS[panel] / "outcomes.csv",
            labels.to_csv(index=False, lineterminator="\n").encode(),
            check,
        )
        records = []
        for name, subset in leave_out(data):
            result = group(panel, subset, name, dr.methods(panel), dr.SLOTS[panel])
            r, g, d, b = result
            rows.extend(r)
            gains.extend(g)
            detail.extend(d)
            records.append(b)
        summary.extend(records)
        all_rows = next(r for r in records if r["subset"] == "all")
        omitted = [r for r in records if r["subset"].startswith("omit_")]
        criteria = {
            k: all_rows[k]
            for k in ("enough", "beat_random", "gain_two", "higher_yield", "better_ap")
        }
        criteria["beat_after_removal"] = bool(omitted) and all(
            r["evaluable"] and r["beat_direct"] and r["beat_earlier"] for r in omitted
        )
        criteria["seed_rule"] = panel != dr.DRUG or chosen.lower_vs_original.gt(0).all()
        decisions.append(
            {
                "panel": panel,
                "passes_rank_check": all(criteria.values()),
                "expression": ready,
                "eligible": all(criteria.values()) and ready,
                **criteria,
            }
        )
    for name, t in (
        ("trials", rows),
        ("trial_choices", detail),
        ("trial_gains", gains),
        ("trial_checks", summary),
        ("trial_decision", decisions),
    ):
        ls.publish(name, pd.DataFrame(t), check)
    ls.publish("trial_seeds", seeds, check)
    print(pd.DataFrame(decisions).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.check)
