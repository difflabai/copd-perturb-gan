"""Read the published S1B fractions from the PDF and keep epithelial damage separate."""

import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parents[2] / "rounds" / "2026-12-12-cilia"
PAPER = "1c7c961c825b2d0c9fddc7f6aca3e8cc4a32200a774d71eb5de8aa1ca48fb67f"
PICKS = "66c56cafa0efa9d5f3a7c3e2605e3c49d31215268701aa3a02ea776b0f8c370c"
CHOICES = "3228a3db049124837701d2f519245da6aa46c9e730598db1371bfe031d80f2e3"
PANEL = "f17743542365a7329d2438776a4c51bd4363864b4296093439f84e36c3f28c39"
# Left-to-right S1B axis order, from the rendered labels (not the PDF text extraction order).
LABELS = [
    ("untreated", ""),
    ("DMSO", ""),
    ("DAPT", "10"),
    ("DAPT", "1"),
    ("Semagacestat", "1"),
    ("Semagacestat", "0.125"),
    ("Nirogacestat", "1"),
    ("Nirogacestat", "0.125"),
    ("RO-4929097", "1"),
    ("RO-4929097", "0.125"),
    ("MK-0752", "5"),
    ("MK-0752", "0.625"),
]


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Changed {path.name}")


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(path, rows, write):
    stream = io.StringIO()
    w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    data = stream.getvalue().encode()
    if write:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"Different {path.name}")


def native(file):
    import pymupdf

    verify(file, PAPER)
    with pymupdf.open(file) as pdf:
        page = pdf[1]
        items = [k for k in page.get_images() if k[2:4] == (578, 391)]
        if len(items) != 1:
            raise ValueError("Panel B missing")
        item = items[0]
        placement = page.get_image_rects(item[0], transform=True)
        if len(placement) != 1:
            raise ValueError("Nonunique drawing")
        box, t = placement[0]
        if not (t.d < 0 and t.a > 0 and t.b == t.c == 0 and 146 < box.height < 147):
            raise ValueError("Check vertical orientation")
        # The graph is a raster with a separate transparency channel. Native
        # pixel rows increase upward because the PDF transform inverts it.
        mask = pymupdf.Pixmap(pdf, item[1])
        data = (
            np.frombuffer(mask.samples, dtype=np.uint8).reshape(391, 578).copy() / 255
        )
        caption = " ".join(pdf[2].get_text().split())
        if "At high concentrations, GSIs disrupted epithelial structure" not in caption:
            raise ValueError("Review structural interpretation")
        return data, box.height / 391


def marks(mask, expected):
    idx = np.flatnonzero(mask > 0.35)
    groups = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
    if len(groups) != expected or min(map(len, groups)) < 2:
        raise ValueError("Axis ticks")
    return np.array([np.average(g, weights=mask[g]) for g in groups])


def line(mask, x, origin, top):
    row = np.arange(len(mask))
    part = mask[:, x - 19 : x + 20]
    # Maximum total opacity across the 39-pixel slot, not individual point centres.
    slot = part.sum(axis=1)
    idx = np.where((row > origin + 7) & (row < top - 2), slot, -1).argmax()
    if slot[idx] < 26:
        raise ValueError("No central line")
    wings = part[
        :, (np.abs(np.arange(-19, 20)) >= 10) & (np.abs(np.arange(-19, 20)) <= 14)
    ]
    # Independent check in both wings, away from the error bar and most points.
    left, right = np.split(wings, 2, axis=1)
    z = np.minimum(left.mean(1), right.mean(1))
    support = (row > origin + 7) & (row < top - 2) & (z > 0.45)
    if not support.any() or np.max(abs(row[support] - idx)) > 4:
        raise ValueError("Ambiguous across wings")
    mid = np.average(row[support], weights=z[support])
    if abs(mid - idx) > 1:
        raise ValueError("Line mismatch")
    return int(idx), float(mid)


def fractions(mask, scale):
    if mask.shape != (391, 578) or np.min(mask) < 0 or np.max(mask) > 1:
        raise ValueError("Invalid panel")
    ticks = marks(mask[:, 27:34].mean(axis=1), 6)
    # Ignore the numeric tick label at the left of the vertical axis.
    cols = 40 + marks(mask[:9, 40:].mean(axis=0), 12)
    y0, y1 = ticks[[0, -1]]
    step = y1 - y0
    if not (
        np.abs(np.diff(ticks) - 71).max() < 0.6
        and np.abs(np.diff(cols) - 43).max() < 0.6
        and 350 < step < 360
    ):
        raise ValueError("Unexpected tick spacing")
    error = 1 / (scale * step)
    values = []
    for (name, level), col in zip(LABELS, cols, strict=True):
        centre = round(col)
        y, wing = line(mask, centre, y0, y1)
        f = (y - y0) / step
        values.append(
            {
                "name": name,
                "um": level,
                "x": centre,
                "y": y,
                "y_wings": round(wing, 4),
                "fraction": round(f, 6),
                "one_point": round(error, 6),
            }
        )
    vehicle = values[1]["fraction"]
    for r in values:
        r["vs_vehicle_pp"] = round(100 * (r["fraction"] - vehicle), 3)
    return values


def evaluate(high, low, damage):
    if low is None or high is None:
        return "unknown", "unknown"
    margin = low["fraction"] - high["fraction"]
    delta = high["one_point"] + low["one_point"]
    if abs(margin) <= delta + 1e-12:
        return "unknown", "unknown"
    numerical = "low" if margin > 0 else "high"
    # The registered round explicitly excludes damaged pairs. The separately
    # readable fraction is informative for the original numerical question.
    return numerical, "unknown" if damage else numerical


def assess(values, panel):
    if len(panel) != 8 or len({r["name"] for r in panel}) != 4:
        raise ValueError("Panel")
    ids = {(r["name"], r["um"]): r["inchikey"] + "@" + r["um"] + "uM" for r in panel}
    pairs = []
    labels = []
    for k in range(4, 12, 2):
        high, low = values[k : k + 2]
        name = high["name"]
        if not (name == low["name"] and float(high["um"]) > float(low["um"])):
            raise ValueError("Swapped")
        numerical, decision = evaluate(high, low, True)
        pair = {
            "drug": name,
            "low_um": low["um"],
            "high_um": high["um"],
            "low_fraction": low["fraction"],
            "high_fraction": high["fraction"],
            "gap_pp": round(100 * (low["fraction"] - high["fraction"]), 4),
            "low_vs_vehicle_pp": low["vs_vehicle_pp"],
            "high_vs_vehicle_pp": high["vs_vehicle_pp"],
            "higher_fraction": numerical,
            "high_disruption_reported": True,
            "registered": decision,
        }
        pairs.append(pair)
        for label, r in [("low", low), ("high", high)]:
            key = ids[name, r["um"]]
            labels.append(
                {
                    "id": key,
                    "outcome": "unknown"
                    if decision == "unknown"
                    else "pass"
                    if decision == label
                    else "fail",
                }
            )
    if len({r["id"] for r in labels}) != 8:
        raise ValueError("Duplicate intervention")
    return pairs, labels


def compare(pairs, choices):
    by = {r["drug"]: r for r in pairs}
    if (
        len(choices) != 416
        or len({(r["check"], r["rule"], r["drug"]) for r in choices}) != 416
    ):
        raise ValueError("Omissions")
    methods = sorted({r["rule"] for r in choices})
    output = []
    for label in methods:
        scores = {}
        for row in choices:
            if row["rule"] != label:
                continue
            pair = by[row["drug"]]
            if (row["low"], row["high"]) != (pair["low_um"], pair["high_um"]):
                raise ValueError("Exposure mismatch")
            if row["selected_low"] not in ["True", "False"]:
                raise ValueError("Invalid selection")
            scores.setdefault(row["check"], {})[row["drug"]] = (
                "low" if row["selected_low"] == "True" else "high"
            )
        if len(scores) != 8 or not all(set(d) == set(by) for d in scores.values()):
            raise ValueError("Coverage")
        full = scores.pop("full")

        def wins(pick):
            return sum(pick[k] == by[k]["higher_fraction"] for k in by)

        drop = [wins(x) for x in scores.values()]
        r = {
            "rule": label,
            "numerical_wins": wins(full),
            "known": sum(p["higher_fraction"] != "unknown" for p in pairs),
            "damage_flags": sum(
                full[k] == "high" and by[k]["high_disruption_reported"] for k in by
            ),
            "omit_min": min(drop),
            "omit_max": max(drop),
            "stable_drugs": sum(
                all(x[k] == full[k] for x in scores.values()) for k in by
            ),
        }
        r.update(full)
        output.append(r)
    return output


def run(pdf, write):
    for path, digest in [
        (ROUND / "picks.json", PICKS),
        (HERE / "panel.csv", PANEL),
        (HERE / "choices.csv", CHOICES),
    ]:
        verify(path, digest)
    values = fractions(*native(pdf))
    pairs, labels = assess(values, read(HERE / "panel.csv"))
    compare_table = compare(pairs, read(HERE / "choices.csv"))
    for path, rows in [
        (HERE / "fractions.csv", values),
        (HERE / "paired.csv", pairs),
        (HERE / "numerical.csv", compare_table),
        (ROUND / "outcomes.csv", labels),
    ]:
        save(path, rows, write)
    for row in pairs:
        print(row)
    for r in compare_table:
        print(r["rule"], r["numerical_wins"], r["damage_flags"], r["stable_drugs"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.pdf, a.write)
