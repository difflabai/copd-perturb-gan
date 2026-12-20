"""Replay the 120 stored CellGemma responses from local, disease-matched inputs."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import torch

import cilia_fit as c

BASE = c.OLD / "model"
BASAL = c.a.ROOT / "basal"
with patch.object(sys, "path", [str(c.a.ROOT), str(BASE), *sys.path]):
    import cilia_inference as rules
    from generate import REVISION, batches
    from score import decode, decoder

if rules.HERE != BASE or REVISION != "6212145e0131d3744171739ea5232afc6aaa7c76":
    raise ImportError("Different archived model")


def panel():
    return pd.read_csv(BASE / "panel.csv", dtype=str)


def files():
    inputs = c.a.cd.read(BASE / "inputs.csv")
    # The three-project legacy runner also required unrelated historical run
    # manifests. Rebuild the basal inputs used for these exact predictions only.
    for name in ("profile", "panel.csv"):
        t = inputs[(inputs.project == "basal") & inputs["item"].eq(name)]
        if len(t) != 1:
            raise ValueError("Missing records")
        path = c.a.ROOT.parents[1] / t.source.iloc[0]
        if c.a.cd.stamp(path) != t.sha256.iloc[0]:
            raise ValueError("Changed basal input")
    all_files = [
        BASE / p
        for p in [
            "inputs.csv",
            "prompts.csv",
            "panel.csv",
            "diagnostics.csv",
            "scores.csv",
            "choices.csv",
            "paired.csv",
            "cilia_inference.py",
        ]
    ]
    all_files.extend(
        [
            c.a.ROOT / f
            for f in [
                "basal/profiles.csv.gz",
                "generate.py",
                "score.py",
                "current_v17/cilia_decode.py",
            ]
        ]
    )
    all_files.extend(sorted((BASE / "draws").glob("*.json")))
    return {str(f.relative_to(c.a.ROOT)): c.a.cd.stamp(f) for f in all_files}


@torch.inference_mode()
def replay(folder):
    if not __debug__ or folder.name != REVISION:
        raise ValueError("Wrong snapshot or disabled checks")
    torch.set_num_threads(1)
    history = c.a.cd.read(BASE / "prompts.csv").set_index("file", verify_integrity=True)
    diag = c.a.cd.read(BASE / "diagnostics.csv").set_index(
        ["profile", "seed", "exposure"], verify_integrity=True
    )
    net = decoder(folder)
    active = {}
    seen = set()
    for filename, cfg, prompts, base in batches(
        BASAL, folder, panel=panel().to_dict("records"), cap=8192
    ):
        if (
            filename not in history.index
            or filename in seen
            or hashlib.sha256(json.dumps(prompts).encode()).hexdigest()
            != cfg["prompt_sha256"]
            or cfg["prompt_sha256"] != history.at[filename, "prompt_sha256"]
        ):
            raise ValueError("Wrong input")
        seen.add(filename)
        batch = json.loads((BASE / "draws" / filename).read_text())
        if {**cfg, "project": rules.TASK} != batch["config"] or len(prompts) != 10:
            raise ValueError("Different batch")
        profile, seed = cfg["profile"], cfg["seed"]
        v = {}
        for key, row in zip(cfg["keys"], batch["rows"], strict=True):
            y, n, k = decode(row, base, net)
            old = diag.loc[profile, seed, key]
            if (n, k, row["tokens"], row["truncated"]) != (
                old.recognized,
                old.distinct,
                old.tokens,
                old.capped,
            ):
                raise ValueError("Gene or token count")
            v[key] = y
        blank = (v.pop("blank1") + v.pop("blank2")) / 2
        if len(v) != 8:
            raise ValueError("Missing exposure")
        active.setdefault(profile, {})[seed] = pd.DataFrame(
            {k: y - blank for k, y in v.items()}, index=base.index
        ).sort_index(axis=1)
    if set(history.index) != seen or seen != {
        p.name for p in (BASE / "draws").glob("*.json")
    }:
        raise ValueError("Input coverage")
    return active


def choose(scores, methods):
    codes = {m: m for m in [*methods, "constant", "lower"]}
    # Reuse the exact ranking, tie rule, averaging and omissions.
    with patch.object(rules, "RULES", codes):
        table, _ = rules.allocation(scores, panel())
    return table


def match(q, file, ruleset, index, cols, flags=None):
    def part(df):
        return (
            df[df.rule.isin(ruleset)]
            .set_index(index, verify_integrity=True)
            .sort_index()
        )

    old = part(c.a.cd.read(BASE / file))
    new = part(q)
    if not len(new) or not new.index.equals(old.index):
        raise ValueError("Comparison keys changed")
    np.testing.assert_allclose(
        new[cols].to_numpy(float), old[cols].to_numpy(float), rtol=1.0e-7, atol=5.0e-10
    )
    if flags:
        np.testing.assert_array_equal(new[flags].to_numpy(), old[flags].to_numpy())


def verify(active):
    refs = rules.read_axes()
    methods = list(refs["pair0"])
    scores = rules.predictions(active, refs)
    match(
        scores,
        "scores.csv",
        methods,
        ["exposure", "profile", "rule", "check"],
        ["score"],
    )
    choices = choose(scores, methods)
    match(
        choices,
        "choices.csv",
        methods + ["lower", "constant"],
        ["drug", "rule", "check"],
        ["low_score", "high_score"],
        ["selected_low", "tie"],
    )


def run(snapshot, check):
    locked = files()
    active = replay(snapshot)
    verify(active)
    c.save("forecast.json", {"revision": REVISION, "files": locked}, check)
    print("Verified all 12 batches, 120 rows and original matched choices")
    return active


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.snapshot, args.check)
