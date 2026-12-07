"""Read the bars of Chandra Figures 2 and 3 from their calibrated PDF coordinates."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
PDF_SHA = "101a126ff843f935f7dbf9e463dd9620adafb3438e11134b11d29405e4ee5abf"
# Horizontal 0–100 percent axis paths, ordered by year and then by column.
AXES = {
    "low": [[411, 371, 391], [739, 729, 719], [1178, 1015, 1147]],
    "high": [[380, 486, 360], [820, 810, 800], [1262, 1246, 1277]],
}
# Legend denominators, surgery then medical. Years 1 and 2 share their panels' counts.
DENOM = {
    "low": [[(113, 125), (75, 94), (38, 31)], [(81, 91), (54, 66), (27, 25)]],
    "high": [[(165, 179), (112, 124), (53, 55)], [(110, 133), (78, 90), (32, 43)]],
}
OUTCOMES = ["exercise", "FEV1", "SGRQ", "SOBQ"]


def measure(page, exercise):
    paths = {d["seqno"]: d for d in page.get_drawings()}
    result = []
    for yr, ids in enumerate(AXES[exercise], 1):
        for col, axis in enumerate(ids):
            rect = paths[axis]["rect"]
            assert 108 < rect.width < 118 and rect.height < 1
            perf = ["all", "low", "high"][col]
            rows = {}
            for d in paths.values():
                r = d["rect"]
                if (
                    len(d["items"]) != 1
                    or d["items"][0][0] != "re"
                    or abs(rect.x0 - r.x0) > 0.08
                    or not 4.1 < r.height < 5.4
                ):
                    continue
                offset = rect.y0 - (r.y0 + r.y1) / 2
                if not 1 < offset < 66:
                    continue
                arm = "medical" if d["fill"][0] > 0.5 else "surgery"
                expected = [
                    (56.0 if arm == "surgery" else 60.8) - i * 16.72 for i in range(4)
                ]
                j = min(range(4), key=lambda i: abs(expected[i] - offset))
                if abs(expected[j] - offset) > 2.5:
                    raise ValueError(
                        f"Unmatched bar position at {exercise} {yr} {perf} {offset}"
                    )
                key = (OUTCOMES[j], arm)
                value = r.width / rect.width
                if key in rows and abs(value - rows[key]) > 0.0002:
                    raise ValueError(f"Conflicting filled paths at {key}")
                rows[key] = value
            for outcome in OUTCOMES:
                for arm in ("medical", "surgery"):
                    n = DENOM[exercise][int(yr == 3)][col][int(arm == "medical")]
                    p = rows.get((outcome, arm), 0.0)
                    compatible = [k for k in range(n + 1) if abs(k / n - p) <= 0.005]
                    result.append(
                        {
                            "exercise": exercise,
                            "year": yr,
                            "perfusion": perf,
                            "outcome": outcome,
                            "arm": arm,
                            "eligible": n,
                            "bar_rate": round(p, 6),
                            "compatible_counts": "|".join(str(k) for k in compatible),
                        }
                    )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if hashlib.sha256(args.pdf.read_bytes()).hexdigest() != PDF_SHA:
        raise ValueError("PDF differs from audited Chandra article")
    doc = pymupdf.open(args.pdf)
    rows = measure(doc[3], "low") + measure(doc[4], "high")
    source = json.loads((ROOT / "development.json").read_text())["groups"]
    index = {
        (r["perfusion"], r["arm"]): r
        for r in rows
        if r["exercise"] == "low" and r["year"] == 3 and r["outcome"] == "SGRQ"
    }
    for row in source:
        r = index[row["perfusion"], row["arm"]]
        assert (
            r["compatible_counts"] == str(row["events"])
            and r["eligible"] == row["total"]
        )
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    file = ROOT / "functional.csv"
    if args.write:
        file.write_text(out.getvalue())
    elif file.read_text() != out.getvalue():
        raise ValueError("Bar geometry differs from the archive")
    print(
        "Verified 144 published arm rates, including four independently recovered training counts"
    )
