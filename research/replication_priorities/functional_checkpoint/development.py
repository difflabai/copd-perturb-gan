"""Rebuild the two training groups from the original trial without reading target outcomes."""

import argparse
import hashlib
import sys
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import table

URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0349597.s001"
SHA256 = "13e6242e128fee0eca34968f9f0461c97754d2d7a2df0eb6a49549f835337216"
EXPECTED = 51


def measurements(path):
    sheets = ["expt group (n=25)", "ctrl group (n=26)"]
    frames = []
    for sheet in sheets:
        frame = (
            pd.read_excel(path, sheet_name=sheet, header=2)
            .dropna(subset=["Participant"])
            .set_index("Participant")
        )
        frames.append(frame[["6MWD pre (m)", "6MWD post (m)"]].astype("Float64"))
    walks = pd.concat(frames, keys=sheets).reset_index(level=0, drop=True)
    return pd.DataFrame(
        {"checkpoint": walks.iloc[:, 0] < 350, "shortfall": walks.iloc[:, 1] < 350}
    )


def source_file(path):
    if not path.exists():
        request = Request(URL, headers={"User-Agent": "difflab-study-reproduction/1"})
        with urlopen(request, timeout=90) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Unexpected download digest")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected source digest")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="Path to the trial file, downloaded if missing"
    )
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows = measurements(source_file(args.source))
    if len(rows) != EXPECTED or not rows.index.is_unique or rows.index.hasnans:
        raise ValueError("Unexpected participant inventory")
    counts, flow = [], []
    for profile in (0, 1):
        members = rows.loc[rows.checkpoint == profile, "shortfall"]
        assessed = members.dropna()
        counts.append([profile, len(assessed), int(assessed.sum())])
        flow.append([profile, len(members), len(assessed)])
    flow.append(
        [
            "unavailable",
            int(rows.checkpoint.isna().sum()),
            int(rows.loc[rows.checkpoint.isna(), "shortfall"].notna().sum()),
        ]
    )
    table(HERE / "development.csv", ["profile", "n", "events"], counts, args.write)
    table(
        HERE / "source_flow.csv",
        ["profile", "participants", "outcome_available"],
        flow,
        args.write,
    )


if __name__ == "__main__":
    main()
