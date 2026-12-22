"""Check thresholds in other reports, without adding model inputs or trials."""

import argparse
import json
import re
import subprocess
from pathlib import Path

from iteration_scope import local_imports, require_local

with local_imports():
    import responder_check as counts
    from outside_search import rows, save, stamp, write
    from responder_screen import HERE, OUT
require_local(counts)
DEST = OUT / "thresholds.csv"
INDEX = OUT / "thresholds.json"

ARTICLE = "https://kclpure.kcl.ac.uk/ws/files/344889130/1-s2.0-S0012369225001424-main.pdf#page=7"
SHA = "bc8efa51ab22cbc702d906b1c4aaf1ff9b074f13290a67283536d24c1189f89c"
NOTUS = "https://journal.chestnet.org/article/S0012-3692%2824%2903668-7/fulltext"
FIGURES = [(4, 186, 167), (8, 155, 124), (12, 128, 93)]


def remove(p, k, total, test, other):
    # Never round a derived numerator to a count.
    if total != test + other or not 0 <= k <= test or min(test, other) <= 0:
        raise ValueError("Inconsistent base")
    estimate = (total * p - 100 * k) / other
    rounding = 0.05 * total / other
    if not 0 <= estimate <= 100:
        raise ValueError("Impossible remainder")
    return estimate, rounding


def extract(source, data):
    txt = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "7", "-l", "7", str(source), "-"]
    ).decode()
    part = "\n".join(s[:66] for s in txt.splitlines())
    if not (
        "TABLE 3" in part
        and "SGRQ Total" in part
        and "Opportunity" in part
        and part.count("830") == 2
    ):
        raise ValueError("Check Table 3")
    if not re.search(r"Placebo\s+300 mg q2w", part):
        raise ValueError("Drug column")
    rates = re.findall(r"Responders,a %\s+([\d.]+)\s+([\d.]+)", part)
    if len(rates) < 3 or re.findall(r"SGRQ total score MCID . (\d+)", part)[:3] != [
        "4",
        "8",
        "12",
    ]:
        raise ValueError("Table layout")
    a, b = [
        next(v for v in data["counts"] if v["trial"] == n)
        for n in ["NCT03930732", "NCT04456673"]
    ]
    if not all(
        x["comparison"] == "Placebo"
        and x["visit"] == "52 weeks"
        and x["active"] == "Dupilumab 300 mg q2w"
        for x in (a, b)
    ):
        raise ValueError("Check treatment")
    if (int(b["a"]), int(b["c"])) != FIGURES[0][1:]:
        raise ValueError("Check NOTUS")
    tn, tm = int(b["n"]), int(b["m"])
    out = []
    for (cut, u, v), (p, q) in zip(FIGURES, rates[:3], strict=True):
        c, d = float(q), float(p)
        r, s = remove(c, u, 830, tn, int(a["n"]))
        f, g = remove(d, v, 830, tm, int(a["m"]))
        if cut == 4:
            for expected, margin, num, den in [(r, s, "a", "n"), (f, g, "c", "m")]:
                if abs(100 * int(a[num]) / int(a[den]) - expected) > margin + 1e-10:
                    raise ValueError("Failed check against known BOREAS proportion")
        elif not out:
            raise ValueError("First validate the known threshold")
        effect = counts.contrast(u, tn, v, tm)
        out.append(
            dict(
                cutoff=cut,
                pooled_n_per_arm=830,
                pooled_pct=c,
                pooled_placebo_pct=d,
                notus_source=NOTUS,
                notus_drug=u,
                notus_n=tn,
                notus_placebo=v,
                notus_m=tm,
                **{"notus_" + k: y for k, y in effect.items()},
                boreas_n=a["n"],
                boreas_m=a["m"],
                boreas_pct_estimate=r,
                boreas_placebo_pct_estimate=f,
                boreas_gap_estimate=r - f,
                boreas_precision_min=r - f - s - g,
                boreas_precision_max=r - f + s + g,
            )
        )
    for k in (
        "pooled_pct",
        "pooled_placebo_pct",
        "notus_drug",
        "notus_placebo",
        "boreas_pct_estimate",
        "boreas_placebo_pct_estimate",
    ):
        y = [t[k] for t in out]
        if sorted(y, reverse=True) != y:
            raise ValueError("Not nested")
    return out


def manifest():
    return {
        "article": ARTICLE,
        "source_sha256": SHA,
        "inputs": {
            p.relative_to(HERE).as_posix(): stamp(p)
            for p in [
                HERE / "RESPONDERS_THRESHOLDS_PLAN.md",
                Path(__file__),
                OUT / "checks.json",
                DEST,
            ]
        },
    }


def locked():
    counts.locked()
    if json.loads(INDEX.read_text()) != manifest():
        raise ValueError("Changed thresholds")
    return rows(DEST)


def run(source, check):
    if not source:
        if not check:
            raise ValueError("Supply the published file")
        return locked()
    if stamp(source) != SHA:
        raise ValueError("Wrong source")
    result = extract(source, counts.locked())
    save(DEST, result, check)
    write(
        INDEX, (json.dumps(manifest(), indent=2, sort_keys=True) + "\n").encode(), check
    )
    return locked()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
