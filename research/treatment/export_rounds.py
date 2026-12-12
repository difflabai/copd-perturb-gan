"""Replay fixed ordered CSV choices in the shared report format.

These are retrospective exports. The CSV files predate their corresponding
tests. Rebuilding a report creates no prospective evidence.
"""

import argparse
import csv
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path, **filters):
    with (HERE / path).open(newline="") as f:
        return [
            r for r in csv.DictReader(f) if all(r[k] == v for k, v in filters.items())
        ]


def result(v):
    return {
        "True": "pass",
        "False": "fail",
        "": "unknown",
        "hit": "pass",
        "miss": "fail",
        "unknown": "unknown",
    }[v]


def export(
    name,
    title,
    endpoint,
    comment,
    folder,
    commit,
    picks,
    scored,
    labels,
    identity,
    outcome,
    write=False,
    rule="rule",
    rank="rank",
):
    order = {name: [] for name in labels.values()}
    assert set(labels) == {r[rule] for r in picks}
    for r in sorted(picks, key=lambda r: int(r[rank])):
        values = order[labels[r[rule]]]
        assert int(r[rank]) == len(values) + 1
        key = identity(r)
        assert key and key not in values
        values.append(key)
    assert len({len(v) for v in order.values()}) == 1
    keys = {k for v in order.values() for k in v}
    outcomes = {}
    for r in scored:
        key = identity(r)
        if key in keys:
            v = outcome(r)
            assert v in {"pass", "fail", "unknown"} and outcomes.setdefault(key, v) == v
    assert outcomes.keys() == keys
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["id", "outcome"])
    writer.writerows(sorted(outcomes.items()))
    meta = {
        "title": title,
        "endpoint": endpoint,
        "design": f"{comment} Retrospective export of ordered choices committed at {commit} before scoring.",
        "source": f"research/treatment/{folder}/README.md",
    }
    path = HERE.parent / "rounds" / ("2026-12-12-" + name)
    for file, content in [
        ("picks.json", order),
        ("round.json", meta),
        ("outcomes.csv", buf.getvalue()),
    ]:
        text = (
            content
            if isinstance(content, str)
            else json.dumps(content, indent=2, ensure_ascii=False) + "\n"
        )
        target = path / file
        if write:
            path.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        else:
            assert target.read_text() == text, target
    print(
        name,
        [
            (
                sum(outcomes[k] == "pass" for k in v),
                sum(outcomes[k] == "unknown" for k in v),
            )
            for v in order.values()
        ],
    )


def replay(write):
    export(
        "growth",
        "Growth in a second airway library",
        "Growth Z above 1.96 at the selected concentration.",
        "One donor. Both structure rules picked 5 µM. A growth signal cannot establish barrier recovery.",
        "airway",
        "52c3d52",
        read("airway/picks.csv", omit_known="False"),
        read("airway/choices.csv", omit_known="False", selected="True"),
        {
            "prior_growth": "Nearest growth hit",
            "ridge": "Chemical kernel ridge",
            "measured": "CellGemma and measured contrasts",
            "v17": "CellGemma and saved v17",
            "v17_current": "CellGemma and refitted v17",
        },
        lambda r: r["name"] + "@" + r["um"] + "uM",
        lambda r: result(r["hit"]),
        write,
    )
    for line in ["BEAS-2B", "A549"]:
        export(
            "tubulin-" + line.lower(),
            line + " tubulin response",
            "Cellular tubulin EC50 at or below 300 nM.",
            "This tests transfer from enzyme assays. A positive result cannot establish activity in COPD donors.",
            "hdac6",
            "544b264",
            read("hdac6/cell_picks.csv", cell=line),
            read("hdac6/cell_outcomes.csv", cell=line),
            {
                "measured": "Measured enzyme",
                "neighbor_potency": "Three neighbors, potency",
                "trees_potency": "Trees, potency",
                "ridge_potency": "Ridge, potency",
                "nearest_active": "Nearest selective hit",
                "neighbors": "Three neighbors, selectivity",
                "trees": "Trees, selectivity",
                "ridge": "Ridge, selectivity",
            },
            lambda r: r["key"],
            lambda r: result(str(float(r["cell_nm"]) <= 300)),
            write,
            rank="slot",
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    replay(p.parse_args().write)
