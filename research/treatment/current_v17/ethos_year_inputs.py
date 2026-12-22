"""Join the two follow-up windows without adding people who appear in both."""

import json
import re
import subprocess
from pathlib import Path

import pandas as pd

from inhaler_benefit_inputs import HERE, LOCK, frozen, sha

OUT = HERE / "ethos_year"
SUPPLY = OUT / "appendix.csv"
EXPOSURE = OUT / "exposure.csv"
ARMS = ["BGF320", "BGF160", "GFF", "BFF"]
DOCS = {
    k: v
    for k, v in json.loads((HERE / "inhaler_sources.json").read_text()).items()
    if k in ("ethos-extra.pdf", "ethos-paper.pdf")
}


DOCS["synopsis.pdf"] = {
    "url": "https://portal.dimdi.de/data/ctr/O-2715529-1-0-1B1C11-20210610122040.pdf",
    "sha256": "d1b74122832771148809fe164ac9ea77b3f1e485c248ea85c8c38cc471c16784",
}


def exposure(t):
    e = pd.read_csv(EXPOSURE)
    if (
        e.group.tolist() != ARMS[:3]
        or e.iloc[:, :4].isna().any().any()
        or e.iloc[:2].isna().any().any()
        or not e.iloc[2, 4:].isna().all()
    ):
        raise ValueError("Expected time on treatment for the three relevant groups")
    if not (
        pd.api.types.is_integer_dtype(e.events.dtype)
        and (e.events >= t.full_confirmed[:3] + t.in_both_windows[:3]).all()
        and (e.person_years > 0).all()
        and (abs(e.events * 1000 / e.person_years - e.events_per_1000_py) < 0.05).all()
        and (e.low[:2] > 0).all()
        and (e.low[:2] < e.first_event_hr_vs_gff[:2]).all()
        and (e.first_event_hr_vs_gff[:2] < e.high[:2]).all()
    ):
        raise ValueError("Distinct people, confirmed episodes and time at risk")
    return e


def validate(t):
    if t.group.tolist() != ARMS:
        raise ValueError("Expected all four arms in trial order")
    extra = t[["treated", "mitt", "responders_52", "tenths_52", "after_24"]]
    if (
        any(not pd.api.types.is_integer_dtype(col) for col in extra.dtypes)
        or (extra < 0).any().any()
    ):
        raise ValueError("Need nonnegative integer counts")
    if not (
        list(t[["started", "treated", "mitt", "safety"]].sum())
        == [8588, 8573, 8509, 8529]
        and (t.started >= t.treated).all()
        and (t.treated >= t.safety).all()
        and (t.safety >= t.mitt).all()
        and (t.mitt >= t.efficacy).all()
        and (t.efficacy >= t.responders_52).all()
        and (
            (2000 * t.responders_52 - 2 * t.tenths_52 * t.efficacy).abs() < t.efficacy
        ).all()
    ):
        raise ValueError("Check Figure 1 and appendix response totals")
    both = t.confirmed + t.after_24 - t.full_confirmed
    if not ((both >= 0) & (both <= t.confirmed) & (both <= t.after_24)).all():
        raise ValueError("Impossible counts across windows")
    return t.assign(in_both_windows=both, only_after_24=t.after_24 - both)


def inputs():
    old = frozen().query("trial=='ETHOS'").reset_index(drop=True)
    new = pd.read_csv(SUPPLY)
    if old.group.tolist() != ARMS or new.group.tolist() != ARMS:
        raise ValueError("Trial group order")
    return validate(old.merge(new, on="group", validate="1:1"))


def page(pdf, n):
    content = subprocess.check_output(
        ["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(pdf.resolve()), "-"],
        encoding="utf-8",
    )
    return " ".join(content.split())


def verify_pdfs(cache: Path, t):
    """Optional independent check of the manual transcription. PDFs stay local."""
    paper, extra = cache / "ethos-paper.pdf", cache / "ethos-extra.pdf"
    for doc in [paper, extra]:
        if sha(doc) != DOCS[doc.name]["sha256"]:
            raise ValueError("Source bytes changed for " + doc.name)
    e = exposure(t)
    table = page(paper, 12).split("Confirmed pneumonia", 1)[1]
    pairs = re.findall(r"(\d+) \((\d+\.\d)\)", table)
    if [(int(i), float(r)) for i, r in pairs[1:6:2]] != list(
        zip(e.events, e.events_per_1000_py, strict=True)
    ) or [int(i) for i, _ in pairs[:6:2]] != t.full_confirmed[:3].tolist():
        raise ValueError("People and episodes in Table 3")
    hazard = page(extra, 32).split("Time to first confirmed pneumonia", 1)[1]
    for row in e.iloc[:2].itertuples():
        if (
            f"{row.first_event_hr_vs_gff:.2f} ({row.low:.2f} to {row.high:.2f})"
            not in hazard
        ):
            raise ValueError("Time to first confirmed pneumonia in Table S7")
    f = page(paper, 5)
    sizes = [
        int(v)
        for v in re.findall(
            r"(\d{4}) (?:Were assigned|Received any amount|Were included)", f
        )
    ]
    # Figure 1 reverses the two analysis boxes for the last two groups.
    paired = [
        x
        for i, row in t.iterrows()
        for x in ([row.mitt, row.safety] if i < 2 else [row.safety, row.mitt])
    ]
    if sizes != t.started.tolist() + t.treated.tolist() + paired:
        raise ValueError("Figure 1 counts")
    q = page(extra, 28).split("Percentage of patients achieving", 1)[-1]
    values = " ".join(
        f"{r.responders_52} ({r.tenths_52 / 10:.1f})" for r in t.itertuples()
    )
    denoms = " ".join(map(str, t.efficacy))
    if (
        "SGRQ total score at Week 52" not in q
        or f"evaluated {denoms} Responders, n (%) {values}" not in q
    ):
        raise ValueError("Week 52 questionnaire counts")
    s = page(extra, 33).split("Pneumonia Patients", 1)[-1]
    blocks = re.findall(r"(\d+) \(\d+\.\d\)", s)
    fields = ["full_confirmed", "confirmed", "after_24", "full_serious_confirmed"]
    expected = [int(n) for field in fields for n in [*t[field], t[field].sum()]]
    if "After 24 weeks" not in s or list(map(int, blocks[-20:])) != expected:
        raise ValueError("Table S8 case counts")


def verify_synopsis(pdf, t):
    if sha(pdf) != DOCS["synopsis.pdf"]["sha256"]:
        raise ValueError("Source bytes changed for the trial synopsis")
    s = page(pdf, 25)
    e = exposure(t)
    if not (
        f"({e.person_years[2]:.2f} person-years)" in s
        and f"({e.person_years[0]:.2f} and {e.person_years[1]:.2f} person-years" in s
    ):
        raise ValueError("Check total time on study drug")


def manifest():
    return {
        "plan": "7551e4922c83cf3f7bc3675c93d0408f530c5c77",
        "pdfs": DOCS,
        "prior": sha(LOCK),
        "inputs": {
            p.name: sha(p)
            for p in [
                HERE / "ETHOS_YEAR_PLAN.md",
                SUPPLY,
                EXPOSURE,
                HERE / "ethos_year_inputs.py",
            ]
        },
    }
