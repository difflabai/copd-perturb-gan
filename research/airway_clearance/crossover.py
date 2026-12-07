"""Recover within-person airway-clearance, quality-of-life and walking changes."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/13051862"
SHA = "0d6fd5f554acba7492b88b9d987a08767c2cb2ace7ee96dc7db2f729581ee36f"


def evaluate(file):
    if not file.exists():
        with urlopen(URL, timeout=25) as stream:
            file.write_bytes(stream.read())
    assert hashlib.sha256(file.read_bytes()).hexdigest() == SHA
    page = subprocess.check_output(
        ["pdftotext", "-f", "2", "-l", "2", "-layout", str(file), "-"], text=True
    )
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "study_subject",
            "sputum_group",
            "ease_gain",
            "sgrq_gain",
            "walk_gain_m",
            "global_gain",
            "mri_gain",
            "sessions_per_day",
            "adherent_days_percent",
            "walk_check_m",
            "sgrq_check",
        ]
    )
    groups = {"SP": [], "NSP": []}

    def num(v):
        return np.nan if v == "-" or v.startswith("NA") else float(v)

    for line in page.splitlines():
        cols = line.split()
        if len(cols) < 3 or cols[1] not in groups or not cols[0].rstrip("a").isdigit():
            continue
        assert len(cols) == 28
        walk = -num(cols[23])
        health = num(cols[24])
        ease = num(cols[25])
        global_gain = num(cols[26])
        walk_check = num(cols[16]) - num(cols[9])
        health_check = num(cols[10]) - num(cols[17])
        assert (
            np.isclose(walk, walk_check, equal_nan=True)
            and abs(health - health_check) <= 1
        )
        gains = [
            ease,
            health,
            walk,
            global_gain,
            num(cols[27]),
            num(cols[3]),
            num(cols[4]),
            walk_check,
            health_check,
        ]
        groups[cols[1]].append(gains)
        writer.writerow(
            [cols[0].rstrip("a"), cols[1], *["" if np.isnan(x) else x for x in gains]]
        )
    result = {}
    for g, data in groups.items():
        a = np.array(data)
        e = a[:, 0] >= 1
        h = a[:, 1] >= 4
        w = a[:, 2] >= 25
        known = np.isfinite(a[:, 2])
        result[g] = {
            "n": len(a),
            "ease": int(e.sum()),
            "health": int(h.sum()),
            "global": int((a[:, 3] >= 1).sum()),
            "walk_n": int(known.sum()),
            "walk25": int(w.sum()),
            "walk26": int((a[:, 2] >= 26).sum()),
            "ease_and_health": int((e & h).sum()),
            "ease_and_walk": int((e & w).sum()),
            "ease_with_measured_walk": int((e & known).sum()),
            "triple": int((e & h & w).sum()),
            "triple_missing_walk_eligible": int((e & h & ~known).sum()),
            "ease_and_health_via_rounded_endpoints": int((e & (a[:, 8] >= 4)).sum()),
            "mean_sessions_per_day": float(a[:, 5].mean()),
            "mean_adherent_days_percent": float(a[:, 6].mean()),
            "mri_n": int(np.isfinite(a[:, 4]).sum()),
        }
    assert [result[g]["n"] for g in groups] == [14, 13]
    return result, out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    r, c = evaluate(args.pdf)
    for name, text in [
        ("crossover.json", json.dumps(r, indent=2, allow_nan=False) + "\n"),
        ("crossover.csv", c),
    ]:
        dest = ROOT / name
        if args.write:
            dest.write_text(text)
        else:
            assert dest.read_text() == text
