"""Evaluate the committed risk or development lists. No refits on the benchmark."""

import json

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from resources import BASE, LABELS, PRIMARY, SCORES, K, folder, freeze, save, trial


def projected(frame, stage):
    keys = SCORES if stage == 0 else list(LABELS)
    top = {
        k: frame.sort_values([k, "target"], ascending=[False, True]).gene.values[:K]
        for k in keys
    }
    return top


def block_limits(frame, baseline, primary):
    # Retain each list's observed membership and resample entire chromosomes in pairs.
    chromosome = frame.chromosome.to_numpy(str)
    groups, group = np.unique(chromosome, return_inverse=True)
    gains = np.bincount(group, weights=primary.astype(float) - baseline.astype(float))
    counts = np.random.default_rng(20261212).multinomial(
        len(groups), np.ones(len(groups)) / len(groups), 5000
    )
    return np.quantile(counts @ gains, [0.025, 0.975])


def assess(d, sets, stage, passed, evidence):
    hits = {}
    details = []
    for code, g in sets.items():
        mask = d.gene.isin(g).to_numpy()
        if mask.sum() != K:
            raise ValueError("Count or identity mismatch")
        hits[code] = mask & passed
    primary = PRIMARY[stage]
    baseline = set(
        BASE
        + ([] if stage == 0 else ["genetics", "measured_genetics", "popular_genetics"])
    )
    selected = []
    for code, g in sets.items():
        marked = d.gene.isin(g).to_numpy()
        n = int(sum(hits[code]))
        positives = int(sum(passed))
        lo, hi = block_limits(d, hits[code], hits[primary])
        supported = set(d.target[hits[code]])
        # Distinct record IDs need not represent independent genomic regions or trials.
        records = (
            evidence[evidence.targetId.isin(supported)].ref.nunique()
            if len(supported)
            else 0
        )
        ap = average_precision_score(passed, d[code]) if positives else np.nan
        details.append(
            {
                "method": code,
                "hits": n,
                "k": K,
                "records": records,
                "available": len(d),
                "positive": positives,
                "expected": K * positives / len(d),
                "average_precision": ap,
                "shared_with_primary": int(
                    sum(marked & d.gene.isin(sets[primary]).to_numpy())
                ),
                "gain_over_method": int(hits[primary].sum()) - n,
                "gain_lower": lo,
                "gain_upper": hi,
                "baseline": code in baseline,
                "primary": code == primary,
            }
        )
        for i, gene in enumerate(g):
            row = d.loc[d.gene == gene].iloc[0]
            selected.append(
                {
                    "method": code,
                    "rank": i + 1,
                    "gene": gene,
                    "target": row.target,
                    "value": row[code],
                    "pass": bool(hits[code][d.gene.to_list().index(gene)]),
                }
            )
    result = pd.DataFrame(details)
    comp = result[result.baseline]
    main = result[result.primary].iloc[0]
    advance = bool(
        main.positive >= 5
        and main.hits >= 2 + comp.hits.max()
        and main.hits > main.expected
        and main.average_precision > comp.average_precision.max()
        and comp.gain_lower.min() > 0
    )
    result["primary_pass"] = advance
    return result, pd.DataFrame(selected)


def score(study, stage, d, truth, evidence, write, alt=False):
    name = ["risk", "clinical"][stage] + ("_strict" if alt else "")
    # Verify the entire committed list and all candidate scores before joining.
    freeze(d, study, stage, False)
    ordered = projected(d, stage)
    if {LABELS[k]: list(x) for k, x in ordered.items()} != json.loads(
        (trial(study, stage) / "picks.json").read_text()
    ):
        raise ValueError("Changed selections")
    y = d.target.isin(truth).to_numpy()
    result, selected = assess(d, ordered, stage, y, evidence)
    save(folder(study) / (name + "_scores.csv"), result, write)
    if not alt:
        save(folder(study) / (name + "_selected.csv"), selected, write)
        choices = {gene for choice in ordered.values() for gene in choice}
        t = d[["gene"]].copy()
        t["outcome"] = np.where(y, "pass", "fail")
        t = t[t.gene.isin(choices)].rename(columns={"gene": "id"}).sort_values("id")
        save(trial(study, stage) / "outcomes.csv", t, write)
    print(
        study,
        name,
        len(d),
        int(y.sum()),
        dict(zip(result.method, result.hits, strict=True)),
        flush=True,
    )


def frozen(study, stage):
    folder_name = ["expression.csv.gz", "combined.csv.gz"][stage]
    frame = pd.read_csv(
        folder(study) / folder_name,
        dtype={"chromosome": str},
        keep_default_na=False,
        float_precision="round_trip",
    )
    freeze(frame, study, stage, False)
    return frame
