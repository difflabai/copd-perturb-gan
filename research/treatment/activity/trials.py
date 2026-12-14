"""Public clinical trial inputs. No patient-level output or row identifiers."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SHA = {
    "acbt": "13e6242e128fee0eca34968f9f0461c97754d2d7a2df0eb6a49549f835337216",
    "imt": "6cfa2485cb6c7a27899a359a3c6c84178beac71c8adc77687cb7ca797493c615",
}
# Intervention, comparator. Methods of the two trials.
ASSIGNED = {"acbt": (29, 29), "imt": (17, 18), "steps": (41, 39)}
ENDPOINTS = {
    "acbt": ["walk", "cat", "d12", "mmrc", "fev1", "ratio"],
    "imt": ["walk", "bbs", "abc", "tug", "sls", "pimax"],
    "steps": ["walk"],
}
FEATURES = {
    "acbt": [*ENDPOINTS["acbt"], "female", "bmi"],
    "acbt_ambiguous": [*ENDPOINTS["acbt"], "female", "bmi", "predicted"],
    "imt": [*ENDPOINTS["imt"], "gold"],
    "steps": ["walk"],
}


def load(folder, key):
    path = folder / (key + ".xlsx")
    if sha256(path.read_bytes()).hexdigest() != SHA[key]:
        raise ValueError("Unexpected source file " + key)
    if key == "acbt":
        arms = pd.read_excel(path, sheet_name=None, header=2, engine="openpyxl")
        if list(arms) != ["expt group (n=25)", "ctrl group (n=26)"]:
            raise ValueError("sheet names changed")
        dfs = []
        for a, (name, x) in zip([1, 0], arms.items(), strict=True):
            if (
                len(x) != 26 - a
                or x.Participant.nunique() != len(x)
                or set(x.Sex) != {"M", "F"}
            ):
                raise ValueError(name)
            z = pd.DataFrame(
                {
                    "female": x.Sex.eq("F").astype(int),
                    "bmi": x["BMI (kg/m2)"],
                    "predicted": x["FEV1% "],
                }
            )
            for k, j in {
                "walk": 10,
                "mmrc": 8,
                "d12": 13,
                "cat": 15,
                "fev1": 3,
                "ratio": 5,
            }.items():
                if "pre" not in x.columns[j] or "post" not in x.columns[j + 1]:
                    raise ValueError(k)
                z[k] = x.iloc[:, j]
                z[k + "_post"] = x.iloc[:, j + 1]
            dfs.append(z.assign(extra=a))
    else:
        x = pd.read_excel(path, header=None, engine="openpyxl")
        dfs = []
        for a, start in [(1, 2), (0, 23)]:
            if not x.iloc[start - 2, 0].startswith("Experimental" if a else "Control"):
                raise ValueError("arm")
            arm = x.iloc[start : start + 16]
            if arm.iloc[:, 0].nunique() != 16:
                raise ValueError("Participant count")
            z = pd.DataFrame({"gold": arm.iloc[:, 1]})
            for k, j, delta in [
                ("walk", 10, 19),
                ("bbs", 4, 15),
                ("abc", 2, 16),
                ("tug", 6, 17),
                ("sls", 8, 18),
                ("pimax", 12, 14),
            ]:
                z[k] = arm.iloc[:, j]
                z[k + "_post"] = arm.iloc[:, j + 1]
                diff = z[k + "_post"] - z[k] - arm.iloc[:, delta]
                # The printed ABC levels have fewer digits than the supplied change.
                if diff.abs().max() > (0.1 if k == "abc" else 1e-10):
                    raise ValueError("Change disagrees " + k)
            dfs.append(z.assign(extra=a))
    frame = pd.concat(dfs, ignore_index=True).astype(float)
    if not np.isfinite(frame).all().all():
        raise ValueError("Incomplete observations")
    return frame


def save(name, records, write):
    path = HERE / (name + ".csv")
    s = pd.DataFrame(records).to_csv(
        index=False, float_format="%.8g", lineterminator="\n"
    )
    if write:
        path.write_text(s)
    elif s != path.read_text():
        raise ValueError("Changed " + name)
    print(path.name, len(records))


def cli(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    return p.parse_args()
