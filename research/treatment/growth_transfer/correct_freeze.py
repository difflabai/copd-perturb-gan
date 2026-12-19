"""Lock corrected predictions on the same questions. Reuse unchanged runs by reference."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import comparable_freeze as f
import comparable_cells as cells
import comparable_search as search
import correct_source as fix
from comparable_data import HERE, OUT, read, stamp, save

ROOT = fix.ROOT
PRED = ROOT / "predictions"
META = f.metadata
PLACE = f.place


def corrected_place(test, task=None):
    folder = PLACE(test, task)
    return folder.with_name(folder.name.replace("-recheck-", "-source-"))


def corrected_meta(test, task, n):
    x = META(test, task, n)
    x["title"] = "Corrected lab indicators · " + x["title"].split("? ")[-1]
    x["design"] += (
        " Replayed after seeing the earlier results. Same medicines and outcomes."
    )
    x["source"] = "research/treatment/growth_transfer/SOURCE_FIX.md"
    return x


def forecast_file(panel, frac):
    root = Path("predictions") if panel in fix.PREVIOUS else PRED
    return OUT / root / f"{panel.replace(' ', '_')}_{frac}.csv.gz"


def manifest():
    files = [
        OUT / "lock.json",
        OUT / ROOT / "audit.csv",
        HERE / "SOURCE_FIX.md",
        HERE / "correct_source.py",
        Path(__file__).resolve(),
    ]
    for panel in fix.CHANGED:
        sub = OUT / fix.tool(panel)
        files.extend(sub.glob("proposals_*.json.gz"))
        files.extend(sub.glob("third_*.csv.gz"))
    files.extend((OUT / PRED).glob("*"))
    for k in f.GROUPS:
        for side in [None] if k == f.FIRST else [None, *cells.HALF]:
            files.extend(
                corrected_place(k, side) / j for j in ("round.json", "picks.json")
            )
    return {
        "correction": fix.REPAIR,
        "sha256": {
            str(p.resolve().relative_to(HERE.parents[1])): stamp(p)
            for p in sorted(files)
        },
    }


def frozen():
    f.frozen()
    if json.loads((OUT / ROOT / "lock.json").read_text()) != manifest():
        raise ValueError("Changed correction")


def corrected(panel, frac):
    training = fix.source(panel, frac)
    with (
        patch.object(f, "subdir", fix.tool),
        patch.object(f.half, "source", return_value=training),
        patch.object(f.inputs, "source", return_value=training),
    ):
        shots = f.one(panel, frac)
    unchanged = [*f.BASE, *[v for v in f.COMP if v != fix.OLD], *f.RAW]
    previous = read(OUT / "predictions" / f"{panel}_{frac}.csv.gz")
    pd.testing.assert_frame_equal(
        shots[0][unchanged], previous[unchanged], check_exact=True
    )
    return shots


def lock(check):
    f.frozen()
    details = [[], [], []]
    picks = []
    panels = {}
    for panel in (*fix.PREVIOUS, *fix.CHANGED, f.AV):
        for frac in fix.size(panel) if panel in fix.CHANGED else [100]:
            if panel == f.AV:
                scores = f.average(panels["A"], panels["B"])
            elif panel in fix.PREVIOUS:
                scores = read(forecast_file(panel, frac))
            else:
                scores, *rest = corrected(panel, frac)
                for records, frame in zip(details, rest, strict=True):
                    records.append(frame.assign(panel=panel, percent=frac))
            if panel not in fix.PREVIOUS:
                save(forecast_file(panel, frac), scores, check)
            if frac == 100:
                panels[panel] = scores
                picks.append(
                    f.lists(scores).assign(
                        panel=panel,
                        layout="split" if panel in [*cells.HALF, f.AV] else "full",
                    )
                )
            print(panel, frac, len(scores), flush=True)
    for arm in fix.PREVIOUS:
        q = panels[arm]
        cropped = q[q.id.isin(panels[f.AV].id)].reset_index(drop=True)
        pd.testing.assert_frame_equal(
            cropped[f.BASE], panels[f.AV][f.BASE], check_exact=True
        )
        picks.append(f.lists(cropped).assign(panel=arm, layout="split"))
    q = pd.concat(picks, ignore_index=True)
    old = read(OUT / "predictions/picks.csv.gz")

    def unchanged(a):
        h = a[a.panel.isin(fix.PREVIOUS)].reset_index(drop=True)
        return h.sort_values(
            ["panel", "layout", "test", "scope", "method", "rank"]
        ).reset_index(drop=True)

    pd.testing.assert_frame_equal(unchanged(q), unchanged(old), check_exact=True)
    with (
        patch.object(f, "metadata", corrected_meta),
        patch.object(f, "place", corrected_place),
    ):
        f.rounds(q, panels, check)
    save(PRED / "picks.csv.gz", q, check)
    for k, logs in zip(["weights", "runs", "diversity"], details, strict=True):
        save(PRED / (k + ".csv"), pd.concat(logs, ignore_index=True), check)
    save(ROOT / "lock.json", manifest(), check)
    frozen()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    search.worked()
    lock(p.parse_args().check)
