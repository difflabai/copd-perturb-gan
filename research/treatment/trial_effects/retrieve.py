"""Equal-budget comparison and bounded differences on one frozen trial per drug."""

import json

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from registry import PROJECTS, cli, save, therapy
from trial_rank import LABELS, MAIN, SLOTS, area, freeze

PRIMARY = ["separate", "cell_separate"]
DIRECT = ["direct", "cell_direct"]
SIMPLE = MAIN[2:]
OUTCOMES = {"pass": 1.0, "fail": 0.0, "unknown": np.nan}


def allocate(score, parent, k):
    score = np.asarray(score, dtype=float)
    parent = np.asarray(parent, str)
    if (
        not 0 < k <= len(score)
        or score.shape != parent.shape
        or score.ndim != 1
        or len(set(parent)) != len(parent)
        or not np.isfinite(score).all()
    ):
        raise ValueError("Invalid ranking")
    idx = np.lexsort((parent, -score))
    hard = np.zeros(len(score), int)
    hard[idx[:k]] = 1
    cut = score[idx[k - 1]]
    w = (score > cut).astype(float)
    equal = score == cut
    w[equal] = (k - w.sum()) / equal.sum()
    if not np.isclose(w.sum(), k) or not ((w >= 0) & (w <= 1)).all():
        raise ValueError("Incorrect tie credit")
    return hard, w


def average(y, score):
    ok = np.isfinite(y)
    if not np.any(y[ok] == 1):
        return np.nan
    return average_precision_score(y[ok], np.asarray(score)[ok])


def limits(y, a, b):
    """The same drug outcome applies to both rules, including in a tie."""
    delta = np.asarray(a) - np.asarray(b)
    hit = delta[y == 1].sum()
    unknown = delta[np.isnan(y)]
    return hit + np.minimum(unknown, 0).sum(), hit + np.maximum(unknown, 0).sum()


def leave_out(t):
    yield "all", t
    if not t.covered.all():
        yield "covered", t[t.covered]
    genes = t.genes.map(lambda s: set(s.split("|")))
    for g in sorted(set().union(*genes)):
        drop = genes.map(lambda a, gene=g: gene in a)
        if drop.sum() >= 2:
            yield "omit_" + g, t[~drop]


def evaluate(t, stage, k, slice_name, *, tissue=None):
    if tissue is None:
        primary = PRIMARY[stage]
        methods = list(LABELS) if stage else MAIN
        labels = LABELS
        controls = SIMPLE + (["cell_direct"] if stage else [])
        direct, matched = "direct", DIRECT[stage]
    else:
        primary = "at2_separate"
        methods, labels = list(tissue), tissue
        direct, matched = "basal_direct", "at2_direct"
        controls = [direct, matched]
    if set(t.outcome) - OUTCOMES.keys():
        raise ValueError("Outcome outside frozen vocabulary")
    y = t.outcome.map(OUTCOMES).to_numpy(float)
    common = {
        "panel": stage,
        "subset": slice_name,
        "n": len(t),
        "slots": k,
        "positive": int(np.sum(y == 1)),
        "negative": int(np.sum(y == 0)),
        "missing": int(np.isnan(y).sum()),
    }
    if k > len(t):
        return [], [], [], {**common, "evaluable": False}
    ap = {key: average(y, t[key]) for key in methods}
    selections = {key: allocate(t[key], t.parent, k) for key in methods}
    selections["uniform"] = (np.full(len(t), k / len(t)),) * 2
    summaries, changes, details = [], [], []
    for key, (hard, soft) in selections.items():
        real = key != "uniform"
        rows = {
            **common,
            "rule": key,
            "method": labels.get(key, "Uniform expectation"),
            "ap": ap.get(key, np.nan),
        }
        for tag, w in [("chosen", hard), ("tie", soft)]:
            rows[tag + "_pass"] = w[y == 1].sum()
            rows[tag + "_fail"] = w[y == 0].sum()
            rows[tag + "_unknown"] = w[np.isnan(y)].sum()
        rows["potential_boundary"] = int(np.sum((soft > 0) & (soft < 1)))
        rows["spot_ids"] = (
            "|".join(
                t.loc[hard > 0]
                .sort_values([key, "parent"], ascending=[False, True])
                .parent
            )
            if real
            else ""
        )
        summaries.append(rows)
        if real and slice_name == "all":
            for r, h, w in zip(t.itertuples(index=False), hard, soft, strict=True):
                details.append(
                    {
                        "panel": stage,
                        "rule": key,
                        "parent": r.parent,
                        "trial": r.trial,
                        "name": r.name,
                        "genes": r.genes,
                        "score": getattr(r, key),
                        "chosen": int(h),
                        "tie_weight": w,
                        "outcome": r.outcome,
                    }
                )
        if key == primary:
            continue
        hp, sp = selections[primary]
        lo, hi = limits(y, hp, hard)
        l, h = limits(y, sp, soft)
        changes.append(
            {
                **common,
                "primary": primary,
                "vs": key,
                "shared": int(np.sum(hp * hard)) if real else np.nan,
                "gain_min": lo,
                "gain_max": hi,
                "tie_gain_min": l,
                "tie_gain_max": h,
                "ap_gain": ap[primary] - ap.get(key, np.nan),
            }
        )
    comp = {a["vs"]: a for a in changes}
    result = {
        **common,
        "evaluable": True,
        "enough": min(common["positive"], common["negative"]) >= 5,
        "beat_random": comp["uniform"]["gain_min"] > 1e-10,
        "gain_two": all(comp[k]["gain_min"] >= 2 for k in controls),
        "better_tie": all(comp[k]["tie_gain_min"] > 1e-10 for k in controls),
        "better_ap": all(comp[k]["ap_gain"] > 1e-10 for k in controls),
        "beat_direct": comp[direct]["gain_min"] > 0,
        "beat_matched": comp[matched]["gain_min"] > 0,
    }
    return summaries, changes, details, result


def external(t, base, stage, k):
    """Replay frozen lists from scores without the outcome and require full joins."""
    x = json.loads((area(base, stage) / "picks.json").read_text())
    if set(x) != {LABELS[key] for key in (LABELS if stage else MAIN)}:
        raise ValueError("Different method list")
    chosen = set()
    for key in LABELS if stage else MAIN:
        selected = (
            t.sort_values([key, "parent"], ascending=[False, True])
            .parent.iloc[:k]
            .tolist()
        )
        if x[LABELS[key]] != selected:
            raise ValueError("Frozen choice changed")
        chosen.update(selected)
    eligible = t[t.parent.isin(chosen)][["parent", "outcome"]].rename(
        columns={"parent": "id"}
    )
    if len(eligible) != len(chosen):
        raise ValueError("Missing outcomes")
    return eligible.sort_values("id")


def complete(g):
    first = next(a for a in g if a["subset"] == "all")
    omitted = [a for a in g if a["subset"].startswith("omit_")]
    for a in g:
        a["all_shared_omissions"] = all(
            b["evaluable"] and b["beat_direct"] and b["beat_matched"] for b in omitted
        )
        a["eligible_for_followup"] = a is first and all(
            a.get(k, False)
            for k in [
                "enough",
                "beat_random",
                "gain_two",
                "better_tie",
                "better_ap",
                "all_shared_omissions",
            ]
        )
    return g


def seed_report(t, observed, k):
    rows = []
    joined = observed[observed.parent.isin(t.parent)]
    for rule in ["cell_separate", "cell_conditional", "cell_direct"]:
        col = rule[5:]
        v = (
            joined[joined.state == col]
            .pivot(index="parent", columns="seed", values="cosine")
            .loc[t.parent]
        )
        if set(v.columns) != {61, 127, 293} or not np.isfinite(v.to_numpy()).all():
            raise ValueError("Missing seed")
        np.testing.assert_allclose(v.mean(axis=1), t[rule], atol=1e-12, rtol=1e-10)
        together, _ = allocate(t[rule], t.parent, k)
        y = t.outcome.map(OUTCOMES).to_numpy(float)
        for seed in v:
            for check, scores in (
                ("alone", v[seed]),
                ("omit", v.drop(columns=seed).mean(axis=1)),
            ):
                chosen, w = allocate(scores, t.parent, k)
                rows.append(
                    {
                        "rule": rule,
                        "seed": seed,
                        "check": check,
                        "slots": k,
                        "common": int((together * chosen).sum()),
                        "passes": int(chosen[y == 1].sum()),
                        "unknown": int(chosen[np.isnan(y)].sum()),
                        "tie_pass": w[y == 1].sum(),
                        "parent": "|".join(t.loc[chosen == 1, "parent"]),
                    }
                )
    return pd.DataFrame(rows)


def score(study, write=False):
    folder = therapy(study)
    outcomes = pd.read_csv(folder / "adjudicated.csv", keep_default_na=False)
    if (
        not outcomes.parent.is_unique
        or not outcomes.trial.is_unique
        or set(outcomes.outcome) - OUTCOMES.keys()
    ):
        raise ValueError("One label per trial")
    results, changes, details, gates = [], [], [], []
    for stage, file in enumerate(["targets.csv", "molecules.csv"]):
        t = pd.read_csv(
            folder / file, keep_default_na=False, float_precision="round_trip"
        )
        freeze(study, t, stage, False)
        if not stage and set(t.parent) != set(outcomes.parent):
            raise ValueError("Outcomes must cover exactly the entire primary panel")
        z = t.merge(
            outcomes[["parent", "trial", "outcome"]],
            on=["parent", "trial"],
            how="inner",
            validate="one_to_one",
        )
        if len(z) != len(t):
            raise ValueError("Missing adjudication")
        k = SLOTS[study] if stage else 5
        chosen = external(z, study, stage, k)
        stage_gates = []
        for tag, frame in leave_out(z):
            summary, c, d, v = evaluate(frame, stage, k, tag)
            results += summary
            changes += c
            details += d
            stage_gates.append(v)
        gates += complete(stage_gates)
        if stage:
            save(
                folder / "seed_checks.csv",
                seed_report(
                    z, pd.read_csv(folder / "rna.csv", float_precision="round_trip"), k
                ),
                write,
            )
        save(area(study, stage) / "outcomes.csv", chosen, write)
    for name, table in [
        ("retrieval", results),
        ("comparisons", changes),
        ("credits", details),
        ("checks", gates),
    ]:
        save(folder / (name + ".csv"), pd.DataFrame(table), write)
    print(
        study,
        pd.DataFrame(results)
        .query("subset=='all'")[
            [
                "panel",
                "rule",
                "positive",
                "negative",
                "missing",
                "chosen_pass",
                "chosen_unknown",
                "tie_pass",
                "ap",
            ]
        ]
        .round(4)
        .to_string(index=False),
    )
    return pd.DataFrame(gates)


if __name__ == "__main__":
    flag = cli(__doc__)
    for disease in PROJECTS:
        g = score(disease, flag)
        print(
            disease,
            "warrants a larger test",
            g.groupby("panel").eligible_for_followup.any().to_dict(),
        )
