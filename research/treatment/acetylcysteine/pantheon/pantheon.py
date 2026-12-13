"""Count the first three ordered events from published calendar-time curves."""

import argparse
import bisect
import csv
import hashlib
import io
import itertools
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
PDF = "465a3bf7df23050c63d539eb7bf2dd9986fbb40989b2a8e57959b1b756b5957e"
N = 482
ARM = ("NAC", "placebo")
TICKS = (0, 30, 90, 180, 270, 360)
RISK = {
    "NAC": [
        [482, 412, 318, 240, 193, 130],
        [482, 472, 420, 362, 314, 230],
        [482, 473, 443, 410, 363, 272],
    ],
    "placebo": [
        [482, 393, 301, 214, 176, 122],
        [482, 463, 412, 334, 290, 216],
        [482, 471, 440, 391, 354, 254],
    ],
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def axes(frame):
    require(
        len(frame) == 12 and all(len(f["items"]) == 1 for f in frame),
        "Twelve axis elements required",
    )
    points = [p["items"][0][1] for p in frame]
    xs = [p[0] for p in points[1:7]]
    ys = [points[0][1], *[p[1] for p in points[7:]]]
    width = xs[-1] - xs[0]
    height = ys[0] - ys[-1]
    require(229 < width < 231 and 131 < height < 132, "Scale")
    require(
        all(
            abs(360 * (x - xs[0]) / width - d) < 0.5
            for x, d in zip(xs, TICKS, strict=True)
        ),
        "Unexpected time scale",
    )
    require(
        all(abs((ys[0] - y) / height - i * 0.2) < 0.001 for i, y in enumerate(ys)),
        "Probability ticks",
    )
    return xs, ys[-1], height


def coordinate(xs, t):
    i = min(len(TICKS) - 1, max(1, bisect.bisect_left(TICKS, t)))
    f = (t - TICKS[i - 1]) / (TICKS[i] - TICKS[i - 1])
    return xs[i - 1] + f * (xs[i] - xs[i - 1])


def points_at(path, axis, arm, event, days):
    xs, top, height = axis
    items = path["items"]
    require(
        path["width"] == 0.5 and len(items) > 100 and all(v[0] == "l" for v in items),
        "Unexpected stroke",
    )
    red, _, blue = path["color"]
    require(
        (arm == "NAC" and blue > red) or (arm == "placebo" and red > blue),
        "Legend mismatch",
    )
    require(all(a[2] == b[1] for a, b in itertools.pairwise(items)), "Broken path")
    xy = [items[-1][2], *[line[1] for line in reversed(items)]]
    require(
        abs(xy[0][0] - xs[0]) < 0.5 and xy[-1][0] > coordinate(xs, max(days) + 1),
        "No support",
    )
    edge = []
    risk = []
    back = 0
    reverse = 0
    for x, y in xy:
        if edge and x < edge[-1]:
            reverse += 1
            back = max(back, edge[-1] - x)
            x = edge[-1]
        edge.append(x)
        risk.append((y - top) / height)
    require(
        back < 0.5
        and min(risk) > -0.002
        and max(risk) <= 1
        and all(a <= b for a, b in itertools.pairwise(risk)),
        "Nonmonotone curve",
    )

    def estimate(t):
        return risk[bisect.bisect_right(edge, coordinate(xs, t)) - 1]

    stroke = path["width"] / height
    table = []
    for t in days:
        a = estimate(t)
        lo = max(0.0, estimate(t - 1) - stroke)
        hi = min(1.0, estimate(t + 1) + stroke)
        require(lo <= a <= hi, "Reading limits")
        n = RISK[arm][event - 1][TICKS.index(t)] if t in TICKS else None
        if n is not None:
            require(n / N <= 1 - lo, "Risk table conflict")
        table.append(
            {
                "arm": arm,
                "event": event,
                "day": t,
                "risk": a,
                "low": lo,
                "high": hi,
                "at_risk": n,
            }
        )
    return table, {
        "arm": arm,
        "event": event,
        "segments": len(items),
        "backward_points": reverse,
        "max_back_points": back,
        "vertical_stroke_probability": stroke,
        "height": height,
        "x_0": xs[0],
        "x_360": xs[-1],
        "x_end": edge[-1],
        "end_risk": risk[-1],
    }


def source(pdf, days):
    require(
        hashlib.sha256(pdf.read_bytes()).hexdigest() == PDF, "Different PANTHEON report"
    )
    import pymupdf

    with pymupdf.open(pdf) as doc:
        page = doc[4]
        f = [a for a in page.get_drawings() if a["width"] == 0.5]
        text = " ".join(page.get_text().split())
        require(len(f) == 44, "Path count mismatch")
        marks = f[:36]
        curves = [a for a in f if len(a["items"]) > 100]
        require(len(curves) == 6, "Six curves required")
        require(
            f[37]["color"] == curves[0]["color"]
            and f[38]["color"] == curves[1]["color"],
            "Check colors",
        )
        for k in range(3):
            row = " ".join(str(RISK[a][k][j]) for j in range(6) for a in ARM)
            require(row in text, "Unmatched risk set")
        table = []
        audit = []
        for i, line in enumerate(curves):
            k = i // 2
            x, y = points_at(
                line, axes(marks[12 * k : 12 * (k + 1)]), ARM[i % 2], k + 1, days
            )
            table.extend(x)
            audit.append(y)
    return table, audit


def aggregate(rows):
    lookup = {(row["day"], row["arm"], row["event"]): row for row in rows}
    require(len(lookup) == len(rows), "Repeated record")
    results = []
    for t in sorted({r["day"] for r in rows}):
        v = {}
        for a in ARM:
            items = [lookup[t, a, i] for i in (1, 2, 3)]
            require(
                all(0 <= p["low"] <= p["risk"] <= p["high"] <= 1 for p in items),
                "Invalid range",
            )
            require(
                all(p["risk"] >= q["risk"] for p, q in itertools.pairwise(items)),
                "Unordered risks",
            )
            if t in TICKS:
                require(
                    all(
                        p["at_risk"] <= q["at_risk"]
                        for p, q in itertools.pairwise(items)
                    ),
                    "Nonnested risk counts",
                )
            for name, ix in [
                ("first", [0]),
                ("second", [1]),
                ("third", [2]),
                ("later", [1, 2]),
                ("capped", range(3)),
            ]:
                for mark in ("low", "risk", "high"):
                    v[a, name, mark] = 100 * sum(items[k][mark] for k in ix)
        record = {"day": t}
        for name in ("first", "second", "third", "later", "capped"):
            for a in ARM:
                record[name + "_" + a] = v[a, name, "risk"]
            for field, placebo, nac in [
                ("gap", "risk", "risk"),
                ("min", "low", "high"),
                ("max", "high", "low"),
            ]:
                record[name + "_" + field] = (
                    v["placebo", name, placebo] - v["NAC", name, nac]
                )
        delta = record["capped_gap"]
        record["later_fraction"] = record["later_gap"] / delta if delta > 0 else None
        record["later_minus_first_min"] = record["later_min"] - record["first_max"]
        record["later_minus_first_max"] = record["later_max"] - record["first_min"]
        results.append(record)
    return results


def store(name, rows, write):
    stream = io.StringIO()
    obj = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    obj.writeheader()
    for record in rows:
        obj.writerow(
            {k: round(x, 8) if isinstance(x, float) else x for k, x in record.items()}
        )
    path = FOLDER / (name + ".csv")
    if write:
        path.write_text(stream.getvalue())
    else:
        require(path.read_text() == stream.getvalue(), "Replay mismatch " + name)


def run(pdf, write):
    days = sorted(set(TICKS[1:]) | set(range(270, 361)))
    raw, audit = source(pdf, days)
    values = aggregate(raw)
    milestones = [r for r in values if r["day"] in TICKS]
    for record in milestones:
        print(
            record["day"],
            *[
                round(record[k], 3) if record[k] is not None else None
                for k in (
                    "first_gap",
                    "second_gap",
                    "third_gap",
                    "later_gap",
                    "capped_gap",
                    "later_fraction",
                    "later_minus_first_min",
                )
            ],
        )
    last = [r for r in values if r["day"] >= 270]
    print(
        "Later > first, conservative",
        sum(r["later_minus_first_min"] > 0 for r in last),
        len(last),
    )
    store("axes", audit, write)
    store("milestones", [r for r in raw if r["day"] in TICKS], write)
    store("burden", milestones, write)
    store(
        "sensitivity",
        [
            {
                key: r[key]
                for key in (
                    "day",
                    "first_gap",
                    "later_gap",
                    "later_minus_first_min",
                    "later_minus_first_max",
                )
            }
            for r in last
        ],
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.pdf, args.write)
