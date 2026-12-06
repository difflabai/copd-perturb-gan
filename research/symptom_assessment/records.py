"""Decode the Chinese Dyspnoea-12 and activity-limitation grades in both groups."""

import pandas as pd

FILE = "acbt-walking.xlsx"
URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0349597.s001"
SHA = "13e6242e128fee0eca34968f9f0461c97754d2d7a2df0eb6a49549f835337216"
N = (26, 25)
HIGH = 36


def decode(path):
    arms = []
    for arm, sheet in enumerate(["ctrl group (n=26)", "expt group (n=25)"]):
        d = pd.read_excel(path, sheet_name=sheet, header=2).dropna(
            subset=["Participant"]
        )
        d = d.rename(
            columns={
                "D-12-C pre": "baseline",
                "D-12-C post": "outcome",
                "mMRC pre": "companion",
                "mMRC post": "followup_companion",
                "FEV1/FVC pre": "ratio",
            }
        )
        d["arm"] = arm
        d["key"] = d.Participant.astype(int).astype(str)
        arms.append(
            d[
                [
                    "key",
                    "arm",
                    "baseline",
                    "companion",
                    "outcome",
                    "followup_companion",
                    "ratio",
                ]
            ]
        )
    return pd.concat(arms, ignore_index=True)
