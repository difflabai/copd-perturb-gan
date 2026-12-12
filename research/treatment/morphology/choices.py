"""Create and check five-slot decisions before opening transfer outcomes."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kernels import METHODS
from panels import OUTCOMES, Study, target
from profiles import write_or_check

ROUND = "2026-12-12-morphology"
VARIANTS = {
    "osteo": ["development", "unmentioned", "low_line", "high_line"],
    "alz": ["no_p38", "tau_common"],
    "copd": [],
}
DISPLAY = {
    "mean": "Training mean",
    "structure3": "Three chemical neighbors",
    "image3": "Three image neighbors",
    "structure": "Chemical kernel",
    "image": "Image kernel",
    "combined": "Equal kernel mixture",
    "length": "Image response length",
    "cellgemma_direct": "CellGemma with measured contrast",
    "cellgemma_gan": "CellGemma with current ParticleGAN",
    "observed_rescue": "First measured neuron rescue",
    "observed_minimum": "First measured minimum margin",
    "tau_atp": "Tau and ATP model",
}
HEADERS = {
    "copd": (
        "Airway growth on the JUMP overlap",
        "Luminescence Z above 1.96 at the selected exposure.",
        "Retrospective family-held predictions. Both concentrations were known. No evidence of barrier improvement is inferred.",
    ),
    "alz": (
        "Neuron and glia preservation on the JUMP overlap",
        "Two of three later repeats meet all six count thresholds.",
        "Retrospective family-held predictions. The two observed rules require screening the entire library. This measures counts in rat cell cultures.",
    ),
    "osteo": (
        "Bone formation warnings from an independent screen",
        "Day 14 ALP per DNA at most 70% of control. A hit is a warning.",
        "External transfer with choices stored before measuring supplementary bars. Selected article examples were known. Low ALP may reflect toxicity. No therapeutic effect is inferred.",
    ),
}


def intervention(disease, row):
    if disease == "copd":
        return f"{row['name']}@{row['um']:g}uM"
    if disease == "alz":
        return row["number"]
    return f"{row['number']} {row['name']}"


def order(study, fraction=1.0, trial=0, drop=False, curve=False):
    pred, detail = study.panel.predict(
        study.y, study.available, study.test, fraction, trial, drop
    )
    score, um = target(study.disease, pred)
    held = study.table.loc[
        study.test, ["key", "number", "name", "match", "jump", "in_article"]
    ]
    held = held.merge(pd.DataFrame(detail), on="key", validate="one_to_one")
    assert held.key.to_list() == study.table.loc[study.test, "key"].to_list()
    raw = {name: (score[i], um[i]) for i, name in enumerate(METHODS)}
    if not curve and not drop:
        raw.update(study.extra)
    frames = []
    for i, (name, (value, dose)) in enumerate(raw.items()):
        part = held.copy()
        if i < len(METHODS) and not curve:
            part[OUTCOMES[study.disease]] = pred[i]
        # Twelve significant digits are the precision stored on disk.
        part["score"] = [float(format(x, ".12g")) for x in value]
        part["um"] = dose
        part["rule"] = name
        part["variant"] = "omit_nearest" if drop else study.variant
        part = part.sort_values(["score", "key", "um"], ascending=[False, True, True])
        assert np.isfinite(part.score).all()
        if study.variant != "lookup":
            part["rank"] = np.arange(1, len(part) + 1)
            part["selected"] = part["rank"] <= 5
        if curve:
            part = part[
                [
                    "key",
                    "family",
                    "n_fit",
                    "n_families",
                    "rule",
                    "score",
                    "um",
                    "rank",
                    "selected",
                ]
            ].copy()
            part["fraction"] = fraction
            part["trial"] = trial
        else:
            part["id"] = [
                intervention(study.disease, r) for r in part.to_dict("records")
            ]
        frames.append(part)
    return pd.concat(frames, ignore_index=True)


def as_json(file, obj, write):
    value = json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if write:
        file.write_text(value)
    else:
        assert file.read_text() == value, file


def save_round(study, main, write):
    path = study.folder.parents[1] / "rounds" / ROUND
    if write:
        path.mkdir(parents=True, exist_ok=True)
    picks = {
        DISPLAY[method]: group.id.to_list()
        for method, group in main[main.selected].groupby("rule", sort=False)
    }
    assert all(len(set(p)) == 5 for p in picks.values())
    title, endpoint, design = HEADERS[study.disease]
    manifesto = {
        "title": title,
        "endpoint": endpoint,
        "design": design,
        "source": "research/treatment/morphology/PROTOCOL.md",
    }
    as_json(path / "picks.json", picks, write)
    as_json(path / "round.json", manifesto, write)


def forecast(disease, folder, write):
    s = Study.load(disease, folder)
    main = order(s)
    choices = [main, order(s, drop=True)]
    for variant in ["exact", "seven", *VARIANTS[disease]]:
        choices.append(order(Study.load(disease, folder, variant)))
    save_round(s, main, write)
    all_predictions = pd.concat(choices, ignore_index=True)
    write_or_check(folder / "forecasts.csv", all_predictions, write)
    look = order(Study.load(disease, folder, "lookup"))
    write_or_check(folder / "comparators.csv", look.drop(columns=["id"]), write)
    print(
        "Predictions",
        disease,
        all_predictions.groupby("variant").key.nunique().to_dict(),
        flush=True,
    )
    trials = [order(s, size, r, curve=True) for size in (0.25, 0.5) for r in range(20)]
    write_or_check(
        folder / "subsamples.csv.gz", pd.concat(trials, ignore_index=True), write
    )
    print("Verified", disease, flush=True)


def options():
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=VARIANTS)
    p.add_argument("repo", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    return (
        args.disease,
        args.repo.resolve() / "research/treatment/morphology",
        args.write,
    )


if __name__ == "__main__":
    forecast(*options())
