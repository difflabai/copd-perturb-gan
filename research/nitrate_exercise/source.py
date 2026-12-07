"""Read the public crossover workbook and reconstruct inputs for whole-sequence holdouts."""

import argparse
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from statistics import mean, median
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DIGEST = "a626f4ae7c04f25f543bdaa112d910d291055d8ac613904d5e1910b7c964f6db"
SEQUENCES = ("placebo_first", "nitrate_first")
URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=info:doi/10.1371/journal.pone.0144504.s002"


@dataclass(frozen=True)
class Pair:
    sequence: str
    peak_saturation: float
    placebo_time: int  # hundredths of a minute, as recorded
    nitrate_time: int
    placebo_oxygen: float
    nitrate_oxygen: float
    placebo_dbp_change: float
    nitrate_dbp_change: float
    current_smoker: int
    pack_years: float

    @property
    def gain(self):
        return self.nitrate_time - self.placebo_time

    @property
    def responder(self):
        return self.gain > 100


def centiminutes(value):
    result = round(value * 100)
    if value <= 0 or abs(result - value * 100) > 1e-6:
        raise ValueError("Expected positive decimal minutes with at most two decimals")
    return result


def load(workbook=None):
    import pandas as pd

    if workbook:
        payload = Path(workbook).read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            payload = response.read()
    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("Source differs from the original participant workbook")
    with pd.ExcelFile(BytesIO(payload), engine="xlrd") as book:
        test = book.parse(
            next(name for name in book.sheet_names if name.strip() == "Isotime data")
        )
        baseline = book.parse("Baseline data")
    test.columns = test.columns.str.strip()
    baseline.columns = baseline.columns.str.strip()
    link = [
        "Sex (1=F, 0=M)",
        "Age (yr)",
        "Height (cm)",
        "Weight (kg)",
        "Endurance time A",
        "Endurance time B",
    ]
    if (
        len(test) != 21
        or not test[link].equals(baseline[link])
        or test.duplicated(link).any()
    ):
        raise ValueError("Cannot verify a unique match across source sheets")
    pairs = []
    for visit, pre in zip(
        test.to_dict("records"), baseline.to_dict("records"), strict=True
    ):
        order = visit["Order first (1=PL, 2=BR)"]
        peak = pre["Peak SaO2"]
        if order not in (1, 2) or not 0 < peak <= 100:
            raise ValueError(
                "Unexpected treatment sequence or pretreatment oxygen saturation"
            )
        pairs.append(
            Pair(
                SEQUENCES[int(order) - 1],
                peak,
                centiminutes(visit["Endurance time A"]),
                centiminutes(visit["Endurance time B"]),
                visit["Isotime VO2 A (ml/min/kg)"],
                visit["Isotime VO2 B (ml/kg/min)"],
                visit["dBP post A"] - visit["dBP pre A"],
                visit["dBP post B"] - visit["dBP pre B"],
                int(pre["Current smoker (0=N, 1=Y)"]),
                pre["Smoking PYH"],
            )
        )
    # Reproduce independent published checks before deriving any treatment contrasts.
    for expected, observed in [
        (
            (640, 565),
            (
                median(p.placebo_time for p in pairs),
                median(p.nitrate_time for p in pairs),
            ),
        ),
        (
            (17.2, 16.6),
            (
                round(mean(p.placebo_oxygen for p in pairs), 1),
                round(mean(p.nitrate_oxygen for p in pairs), 1),
            ),
        ),
        (
            (-1, -7),
            (
                round(mean(p.placebo_dbp_change for p in pairs)),
                round(mean(p.nitrate_dbp_change for p in pairs)),
            ),
        ),
        ((85, 87), (round(test["Rest HR A"].mean()), round(test["Rest HR B"].mean()))),
    ]:
        if observed != expected:
            raise ValueError(
                f"Condition decoding does not match the trial: {observed} versus {expected}"
            )
    return pairs


def training(pairs, held):
    train = [p for p in pairs if p.sequence != held]
    cutoff = median(p.peak_saturation for p in train)
    groups = [Counter(), Counter()]
    for p in train:
        groups[int(p.peak_saturation >= cutoff)][p.gain] += 1
    return {
        "held_sequence": held,
        "training_sequence": train[0].sequence,
        "training_median_saturation": cutoff,
        "gain_histograms": [
            [list(item) for item in sorted(group.items())] for group in groups
        ],
    }


def archive(path, value, write):
    content = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"{path.name} differs from its archive")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    pairs = load(args.workbook)
    for held in SEQUENCES:
        archive(ROOT / "training" / f"{held}.json", training(pairs, held), args.write)
