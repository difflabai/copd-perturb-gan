"""Audit the transcription against the study PDFs used for this analysis."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def extract(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unexpected edition of {path}")
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    return " ".join(text.split())


def confirm(pattern, text):
    if not re.search(pattern, text):
        raise ValueError(f"Missing table evidence for {pattern}")


def pair(events, n):
    return " ".join(
        rf"{e}\s*\({100 * e / total:.1f}\)" for e, total in zip(events, n, strict=True)
    )


def verify(catch_pdf, pace_pdf):
    catch = extract(
        catch_pdf, "3af1e48c6f45d1116aa8ab7dbdd2d9872c1ea45d99ba6769d6774ccdced284c7"
    )
    pace = extract(
        pace_pdf, "c324d2434bc980b36adb276a5186b6d30fe1e49cf3dbde7115fca2a7b9c6cf34"
    )
    d = json.loads((ROOT / "catch.json").read_text())
    r = json.loads((ROOT / "catch_rules.json").read_text())
    n = d["randomized"]
    confirm(rf"GOLD-group \(n={n[0]}\) CRP-group \(n={n[1]}\)", catch)
    for label, values in [
        ("Patients treated with antibiotics", d["initial_antibiotics"]),
        ("30-day treatment failure rate", d["day30_failures"]),
        ("Type 1 No.", r["symptoms_type1"]),
        ("Type 2a purulence present", r["symptoms_type2_with_purulence"]),
        ("CRP≥50mg/L", r["peak_crp_at_least_50_first_day"]),
    ]:
        confirm(re.escape(label) + r".{0,18}?" + pair(values, n), catch)
    rescued_control, rescued_guided = d["later_antibiotic_starts"]
    # The authors spell out the guided numerator and give both conditional percentages.
    if rescued_guided != 21:
        raise ValueError("Expected twenty-one rescue starts in the CRP arm")
    confirm(
        r"Twenty-one patients \(30.4%\) in the CRP group compared to "
        + str(rescued_control)
        + r" patients \(29.7%\) in the GOLD group",
        catch,
    )
    control, guided = d["one_year_serious_adverse_event"]
    confirm(
        rf"serious adverse events occurred in {control} patients .*?GOLD-group .*? compared to {guided} patients",
        catch,
    )
    u = json.loads((ROOT / "pace.json").read_text())
    for name, label in [
        ("initial_prescription", "During index consultation"),
        ("week4_prescription", "During the 4 weeks post"),
        ("week4_reported_use", "During the 4 weeks"),
    ]:
        row = u[name]
        cells = " ".join(
            f"{total} {e} ({100 * e / total:.1f})"
            for total, e in zip(row["assessed"], row["events"], strict=True)
        )
        confirm(re.escape(label + " " + cells), pace)
    ccq = u["week2_ccq"]
    confirm(
        rf"MITT CCQ \(points\) Two weeks post {ccq['assessed'][0]} 2.8 \(0.07\) {ccq['assessed'][1]} 2.6 \(0.07\) "
        + re.escape(
            f"{ccq['adjusted_mean_difference']} ({ccq['ci90'][0]} to {ccq['ci90'][1]})".replace(
                "-", "–"
            )
        ),
        pace,
    )
    confirm(rf"non-inferiority margin of {ccq['noninferiority_margin']}", pace)
    control, guided = u["analysis_population"]
    confirm(
        rf"{control} participants in the usual-care arm and {guided} participants in the CRP",
        pace,
    )
    for e, total in u["initial_prescribing_by_crp_mg_l"].values():
        confirm(rf"{e} out of {total} participants with a CRP", pace)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catch_pdf", type=Path)
    p.add_argument("pace_pdf", type=Path)
    verify(**vars(p.parse_args()))
    print("Verified the source counts in the Dutch and UK trial reports")
