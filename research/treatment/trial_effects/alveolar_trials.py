"""Compare the two COPD tissues with the same labels and trial retrieval code."""

import json

import pandas as pd

from alveolar import HERE, ROUND, RULES, freeze
from registry import cli, save
from retrieve import evaluate, leave_out


def selections(scores, labels):
    freeze(scores, False)
    frame = scores.merge(
        labels[["parent", "trial", "outcome"]],
        on=["trial", "parent"],
        validate="one_to_one",
    )
    if len(frame) != 21 or len(frame) != len(labels):
        raise ValueError("Incomplete COPD comparison")
    chosen = set().union(*json.loads((ROUND / "picks.json").read_text()).values())
    subset = frame[frame.parent.isin(chosen)][["parent", "outcome"]].rename(
        columns={"parent": "id"}
    )
    if set(subset.id) != chosen:
        raise ValueError("Missing labels in overlapping panel")
    return frame, subset.sort_values("id")


def assess(frame, errors):
    rows = []
    changes = []
    details = []
    checks = []
    squared = errors.pivot(index="evaluation", columns="method", values="mse")
    if (
        set(squared.index) != {"fold0", "fold1", "fold2", "GSE171541"}
        or squared.isna().any().any()
    ):
        raise ValueError("Incomplete RNA test")
    better = (
        (squared.separate < squared.direct) & (squared.separate < squared.zero)
    ).all()
    for tag, t in [
        *leave_out(frame),
        ("detected", frame[frame.detected]),
        ("basal_covered", frame[frame.basal_covered]),
    ]:
        r, c, d, g = evaluate(t, "alveolar", 5, tag, tissue=RULES)
        rows += r
        changes += c
        details += d
        g["better_rna"] = bool(better)
        g["advance"] = tag == "all" and bool(better) and g["gain_two"]
        checks.append(g)
    return tuple(pd.DataFrame(a) for a in (rows, changes, details, checks))


def run(write):
    data = pd.read_csv(HERE / "alveolar_scores.csv", float_precision="round_trip")
    t, picks = selections(
        data, pd.read_csv(HERE / "adjudicated.csv", keep_default_na=False)
    )
    outputs = assess(t, pd.read_csv(HERE / "alveolar_errors.csv"))
    for name, z in zip(
        ["retrieval", "comparisons", "credits", "checks"], outputs, strict=True
    ):
        save(HERE / ("alveolar_" + name + ".csv"), z, write)
    save(ROUND / "outcomes.csv", picks, write)
    print(
        outputs[0].query("subset=='all'")[
            ["rule", "chosen_pass", "chosen_unknown", "tie_pass", "ap"]
        ]
    )
    print(outputs[3][["subset", "better_rna", "gain_two", "advance"]])


if __name__ == "__main__":
    run(cli(__doc__))
