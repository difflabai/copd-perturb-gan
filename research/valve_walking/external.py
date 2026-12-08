"""Read the prespecified independent trial endpoints and extension summaries."""

import argparse
import json
import re
import subprocess
from pathlib import Path

import pandas as pd

from source import checked, page, table

FILES = {
    "cross.pdf": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC5339569.1/PMC5339569.1.pdf",
        "fa4dc35ef1028e9c6dc42ebe6234053920fd484eeaef4ed7e6b28878668dac31",
    ),
    "cross_sup.pdf": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC5339569.1/thoraxjnl-2016-208865supp.pdf",
        "fb5abf47fbdaa98edade5fddcd9f0b731b33339f8663c3caa0dcb45d4f7487ed",
    ),
    "transform.pdf": (
        "https://pure.rug.nl/ws/files/49360155/A_Multicenter_RCT_of_Zephyr_Endobronchial_Valve_Treatment_in_Heterogeneous.pdf",
        "06db26e12428d632f9138321e805c93af9f480d59e4a4826d895af2d27a85b2f",
    ),
    "fda.pdf": (
        "https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002B.pdf",
        "5bf5d942903ef90249ccd1738a25932dea13cfc0ab6087750f339f046fd06f3e",
    ),
    "liberate.json": (
        "https://clinicaltrials.gov/api/v2/studies/NCT01796392",
        "35dd9e48a557d7c56be9eebb364fbb00104db4743e625900a11f69751074b5f6",
    ),
}


def extract(folder, write):
    for file, (url, sha) in FILES.items():
        checked(folder / file, url, sha)
    rows = []

    def add(study, months, arm, key, value, n=None, k=None):
        rows.append((study, months, arm, key, value, n, k))

    cross = page(folder / "cross.pdf", 1).replace("−", "-")
    for label, key, sign in [("Δ6MWD", "walk", 1), ("ΔSGRQc total", "sgrq", -1)]:
        line = re.search(r"^" + label + r" (.+)$", cross, re.MULTILINE)[1]
        vals = re.findall(r"(-?[\d.]+) \(([\d.]+)\)", line)
        for s, (mean, sd) in zip(
            ["crossover", "original_reprint", "combined_overlap"], vals, strict=True
        ):
            if s != "combined_overlap":
                add(
                    s,
                    3,
                    "valve",
                    key + "_mean",
                    sign * float(mean),
                    12 if s == "crossover" else 19,
                )
                add(
                    s,
                    3,
                    "valve",
                    key + "_sd",
                    float(sd),
                    12 if s == "crossover" else 19,
                )
    sup = page(folder / "cross_sup.pdf", 7)
    for word, key in [
        (">26m improvement", "walk_gt26"),
        (">4 points reduction", "sgrq_gt4"),
    ]:
        line = next(l for l in sup.splitlines() if word in l)
        ns = re.findall(r"(\d+) \(\d+%\)", line)
        for s, k, n in zip(
            ["crossover", "original_reprint"], ns[:2], [12, 19], strict=True
        ):
            add(s, 3, "valve", key, int(k) / n, n, int(k))
    trans = subprocess.check_output(
        [
            "pdftotext",
            "-layout",
            "-f",
            "26",
            "-l",
            "26",
            str(folder / "transform.pdf"),
            "-",
        ],
        text=True,
    )
    for label, key, sign in [("6MWD", "walk", 1), ("SGRQ total score", "sgrq", -1)]:
        line = next(
            l
            for l in trans.splitlines()
            if re.match(r"^\s*" + label + r"\s+(Meters|Points)", l)
        )
        vals = re.findall(r"(-?[\d.]+)\s*±\s*([\d.]+)", line)
        for arm, (mean, sd) in zip(["valve", "control"], vals, strict=True):
            add("TRANSFORM", 6, arm, key + "_mean", sign * float(mean))
            add("TRANSFORM", 6, arm, key + "_sd", float(sd))
    for label, key in [("6MWD:", "walk_ge26"), ("SGRQ:", "sgrq_ge4")]:
        line = next(
            l for l in trans.splitlines() if l.strip().startswith(label) and "/" in l
        )
        vals = re.findall(r"(\d+)/(\d+) \(([\d.]+)%\)", line)
        for arm, (k, n, pct) in zip(["valve", "control"], vals, strict=True):
            add("TRANSFORM", 6, arm, key, int(k) / int(n), int(n), int(k))
            if abs(float(pct) - 100 * int(k) / int(n)) > 0.1:
                add("TRANSFORM_printed_percent", 6, arm, key, float(pct) / 100)
    fda = " ".join(
        subprocess.check_output(
            ["pdftotext", "-layout", str(folder / "fda.pdf"), "-"], text=True
        ).split()
    )
    bounds = re.search(
        r"6MWD ≥ 25m was ([\d.]+)% vs ([\d.]+)% in treatment vs. Control, respectively. For 6MWD ≥ 54m, the rates were ([\d.]+)% vs ([\d.]+)%",
        fda,
    )
    for key, (a, b) in zip(
        ["walk_ge25", "walk_ge54"], [bounds.group(1, 2), bounds.group(3, 4)]
    ):
        add("LIBERATE", 12, "valve", key, float(a) / 100)
        add("LIBERATE", 12, "control", key, float(b) / 100)
    j = json.loads((folder / "liberate.json").read_text())["resultsSection"][
        "outcomeMeasuresModule"
    ]["outcomeMeasures"]
    for title, key, sign in [
        ("6-minute Walk Distance", "walk", 1),
        ("St. George's Respiratory Questionnaire (SGRQ)", "sgrq", -1),
    ]:
        (o,) = [v for v in j if v["title"] == title]
        assert o["dispersionType"] == "Standard Deviation"
        den = {v["groupId"]: int(v["value"]) for v in o["denoms"][0]["counts"]}
        for v in o["classes"][0]["categories"][0]["measurements"]:
            arm = {"OG000": "valve", "OG001": "control"}[v["groupId"]]
            add(
                "LIBERATE",
                12,
                arm,
                key + "_mean",
                float(v["value"]) * sign,
                den[v["groupId"]],
            )
            add("LIBERATE", 12, arm, key + "_sd", float(v["spread"]), den[v["groupId"]])
    table(
        pd.DataFrame(
            rows,
            columns=[
                "study",
                "months",
                "arm",
                "outcome",
                "observed",
                "reported_n",
                "count",
            ],
        ),
        "external.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.folder, a.write)
