"""Compare gains in the bottom and top published blood eosinophil bands, within trial."""

import argparse
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from itertools import product
from math import exp, log, sqrt
from pathlib import Path
from statistics import NormalDist

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_eval as base
    from inhaler_bone_eval import HERE, publish, stamp, trial
require_local(base, trial)
P = HERE / "inhaler_groups"
SOURCE = HERE / "inhaler_groups_sources.json"
PLAN = HERE / "INHALER_GROUPS_PLAN.md"
INFO = P / "inputs.json"
FILES = ["effects", "contrasts", "pneumonia", "other_inhaler", "rates"]
BANDS = ["<100", "100 to <300", "≥300"]
ENDPOINTS = ["moderate or severe", "severe", "SGRQ"]
Z = NormalDist().inv_cdf(0.975)


def recover(rows, arm_sizes):
    # Every displayed percentage constrains the possible denominator to a small interval.
    # Intersect those ranges with the mutually exclusive totals, including arm four.
    if (
        len(rows) != 26
        or "Confirmed pneumonia" not in rows[16][0]
        or rows[0][1:4]
        != ["BGF 320/14.4/10 µg", "BGF 160/14.4/10 µg", "GFF 14.4/10 µg"]
    ):
        raise ValueError("Check safety table")
    totals = [int(re.search(r"n = (\d+)", rows[i][0]).group(1)) for i in range(2, 6)]
    if totals[1] != sum(totals[2:]) or sum(totals[:2]) != sum(arm_sizes) - 1:
        raise ValueError("Incompatible strata")
    options = []
    for j, n in enumerate(arm_sizes, 1):
        valid = []
        for i in range(2, 6):
            values = []
            for offset in [0, 5, 15, 20]:
                r = re.fullmatch(r"(\d+) \((\d+[.]\d)\)", rows[i + offset][j])
                values.append((int(r[1]), int(r[2].replace(".", ""))))
            # Use integer arithmetic and retain either possible rounding at a half step.
            valid.append(
                [
                    m
                    for m in range(1, n + 1)
                    if all(abs(2000 * a - 2 * b * m) <= m for a, b in values)
                ]
            )
        if any(len(v) > 10 for v in valid):
            raise ValueError("Denominators are not well constrained")
        options.append(
            [(a, c, d) for a, b, c, d in product(*valid) if b == c + d and a + b <= n]
        )
    answers = [
        z
        for z in product(*options)
        if list(map(sum, zip(*z, strict=True))) == [totals[i] for i in [0, 2, 3]]
    ]
    if len(answers) != 1:
        raise ValueError("Need unique solution for denominators")
    return answers[0]


def infections(cache, people):
    xml = ET.parse(cache / "9738173.xml")
    t = list(xml.iter("table-wrap"))
    rows = trial.cells(t[1])
    sizes = recover(rows, [2144, 2124, 2125, 2136])
    obs = people[
        (people.trial == "NCT" + trial.E) & (people.measure == "confirmed pneumonia")
    ].set_index("arm", verify_integrity=True)
    detail = []
    for j, (name, amount) in enumerate(
        [("add-on", 320), ("lower", 160), ("control", 0)]
    ):
        if not 0 <= obs.at[name, "n"] - sum(sizes[j]) <= 1:
            raise ValueError("Check safety sample")
        all_counts = [int(rows[i][j + 1].split()[0]) for i in [17, 19, 20]]
        if sum(all_counts) != obs.at[name, "people"]:
            raise ValueError("Missing pneumonia records")
        if amount == 0:
            continue
        for k, (band, row) in enumerate(zip(BANDS, [17, 19, 20], strict=True)):
            a, b = all_counts[k], int(rows[row][3].split()[0])
            n, m = sizes[j][k], sizes[2][k]
            delta, left, right = base.diff(a, n, b, m)
            detail.append(
                {
                    "study": "ETHOS",
                    "mcg": amount,
                    "band": band,
                    "events": a,
                    "n": n,
                    "control_events": b,
                    "control_n": m,
                    "active_pct": a * 100 / n,
                    "control_pct": b * 100 / m,
                    "extra_per_100": delta,
                    "lower": left,
                    "upper": right,
                }
            )
    return pd.DataFrame(detail)


def publish_effects(cache):
    # ETHOS Figures 1, 3 and 5. Entries are transcribed from the hash-locked images.
    values = {
        320: [
            [(1.03, 0.81, 1.31), (0.78, 0.70, 0.87), (0.48, 0.37, 0.61)],
            [(0.97, 0.60, 1.55), (0.95, 0.74, 1.21), (0.43, 0.25, 0.73)],
            [(1.18, -0.38, 2.73), (-1.69, -2.46, -0.93), (-4.47, -6.38, -2.57)],
        ],
        160: [
            [(0.94, 0.74, 1.20), (0.78, 0.70, 0.87), (0.49, 0.38, 0.63)],
            [(1.10, 0.69, 1.76), (0.96, 0.76, 1.23), (0.47, 0.28, 0.80)],
            [(-0.07, -1.63, 1.50), (-1.11, -1.88, -0.34), (-3.53, -5.43, -1.62)],
        ],
    }
    out = []

    def take(k, mcg, bands, endpoint, weeks, source, entries):
        for i, (name, (x, l, h)) in enumerate(zip(bands, entries, strict=True)):
            if not (l < x < h) or (l <= 0 and endpoint != "SGRQ"):
                raise ValueError("Estimate or units")
            out.append(
                {
                    "study": k,
                    "mcg": mcg,
                    "endpoint": endpoint,
                    "band": name,
                    "position": i,
                    "weeks": weeks,
                    "measure": "point difference"
                    if endpoint == "SGRQ"
                    else "rate ratio",
                    "estimate": x,
                    "lower": l,
                    "upper": h,
                    "source": source,
                }
            )

    for mcg, table in values.items():
        for j, vals in enumerate(table):
            take(
                "ETHOS",
                mcg,
                BANDS,
                ENDPOINTS[j],
                24 if j == 2 else 52,
                f"Figure {1 + j * 2}",
                vals,
            )
    # IMPACT. Check open manuscript for both quintiles and corresponding absolute rates.
    raw = subprocess.run(
        ["pdftotext", "-layout", str(cache / "impact-eos.pdf"), "-"],
        check=True,
        capture_output=True,
    )
    words = " ".join(raw.stdout.decode().replace("·", ".").replace("−", "-").split())
    for marker in [
        "0.88 (0.74, 1.04) at blood eosinophil count <90",
        "0.56 (0.47, 0.66) at ≥310",
        "-0.01 (-1.81, 1.78) and -2.78 (-4.64, -0.92) for SGRQ",
        "0.83 (0.75, 0.91) and 1.03 (0.93, 1.13)",
        "0.94 (0.82, 1.09) and 1.83 (1.61, 2.09)",
        "former smokers (RR [95% CI] FF/UMEC/VI vs UMEC/VI: 0.70",
        "(p=0.011)",
        "count was p=0.44.",
    ]:
        if marker not in words:
            raise ValueError(marker)
    bands = ["<90", "≥310"]
    take(
        "IMPACT",
        100,
        bands,
        ENDPOINTS[0],
        52,
        "Abstract",
        [(0.88, 0.74, 1.04), (0.56, 0.47, 0.66)],
    )
    take(
        "IMPACT",
        100,
        bands,
        "SGRQ",
        52,
        "Abstract",
        [(-0.01, -1.81, 1.78), (-2.78, -4.64, -0.92)],
    )
    rates = []
    for k, a, b in zip(bands, [0.83, 1.03], [0.94, 1.83], strict=True):
        rates.append(
            {
                "study": "IMPACT",
                "band": k,
                "active": a,
                "control": b,
                "fewer_per_100_years": 100 * (b - a),
            }
        )
    return pd.DataFrame(out), pd.DataFrame(rates)


def contrasts(t):
    out = []
    for (study, dose, end), g in t.groupby(["study", "mcg", "endpoint"], sort=False):
        g = g.sort_values("position")
        low, high = g.iloc[0], g.iloc[-1]
        if len(g) != (3 if study == "ETHOS" else 2) or not g.band.is_unique:
            raise ValueError("Missing band")
        rel = end != "SGRQ"
        f = log if rel else float
        inv = exp if rel else float
        x, y = [f(r.estimate) for r in [low, high]]
        a, b = [(f(r.upper) - f(r.lower)) / (2 * Z) for r in [low, high]]
        for rho in [-1, -0.5, 0, 0.5, 1]:
            d = y - x
            se = sqrt(max(0, a * a + b * b - 2 * rho * a * b))
            out.append(
                {
                    "study": study,
                    "mcg": dose,
                    "endpoint": end,
                    "comparison": "ratio" if rel else "difference",
                    "low": low.band,
                    "high": high.band,
                    "correlation": rho,
                    "estimate": inv(d),
                    "lower": inv(d - Z * se),
                    "upper": inv(d + Z * se),
                    "se": se,
                }
            )
    return pd.DataFrame(out)


def direct(cache):
    xml = ET.parse(cache / "11684032.xml")
    t = trial.cells(list(xml.iter("table-wrap"))[1])
    if (
        "Matched" not in t[0][-1]
        or not t[1][0].startswith("Fluticasone-")
        or not t[1][1].startswith("Budesonide-")
    ):
        raise ValueError("Wrong pair")
    output = []
    for row in t[2:7]:
        hz, l, h = map(float, re.findall(r"[0-9.]+", row[7]))
        if not l < hz < h:
            raise ValueError("Hazard ratio")
        output.append(
            {
                "measure": row[0],
                "pairs": 20388,
                "fluticasone_per_1000_years": float(row[5]),
                "budesonide_per_1000_years": float(row[6]),
                "hazard_ratio": hz,
                "lower": l,
                "upper": h,
            }
        )
    return pd.DataFrame(output)


def receipt():
    return {
        str(q.relative_to(HERE)): stamp(q)
        for q in [
            SOURCE,
            PLAN,
            HERE / "inhaler_groups.py",
            base.RESULT,
            trial.INFO,
            *[P / (k + ".csv") for k in FILES],
        ]
    }


def run(cache, check):
    if cache is None:
        if not check or receipt() != json.loads(INFO.read_bytes()):
            raise ValueError("Supply the public records")
        return
    sources = json.loads(SOURCE.read_bytes())
    if len(sources) != 6 or any(
        stamp(cache / k) != v["sha256"] for k, v in sources.items()
    ):
        raise ValueError("Changed study")
    e, r = publish_effects(cache)
    tables = [
        e,
        contrasts(e),
        infections(cache, trial.checked()["people"]),
        direct(cache),
        r,
    ]
    for k, t in zip(FILES, tables, strict=True):
        publish(P / (k + ".csv"), t, check)
    publish(INFO, receipt(), check)
    print(tables[1].query("correlation==0").round(3).to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
