"""Verify the interpretation of arm labels and probability fields in all 50 snapshots."""

import argparse
import re
from collections import Counter, defaultdict
from decimal import Decimal

import pandas as pd

from collect import ROOT, local
from registry import PROJECTS, save, sha, therapy

RILA = "NCT01428453"
# One-based measure and analysis positions in the source. See reconciliation note.
PAPER = {
    (1, 2): ("CSF Aβ40", "0.829"),
    (3, 1): ("CSF total tau", "0.902"),
    (3, 2): ("CSF phosphorylated tau", "0.892"),
    (5, 1): ("CSF albumin quotient", "0.828"),
    (9, 2): ("Overall cognitive composite", "0.982"),
}
ACTIVE = {
    (1, 1): ("CSF Aβ42", "0.133"),
    (4, 1): ("Working memory and executive function", "0.026"),
}
PLACEBO = re.compile(r"\bplacebo(?:s)?\b", re.IGNORECASE)
POST = re.compile(r"posterior|probability|\bpr\s*\(|bayesian", re.IGNORECASE)
ONE = re.compile(r"(?:1|one)[ -]?sided", re.IGNORECASE)
EXPLANATIONS = {
    "NCT00430300": "Active doses with matching placebo capsules",
    "NCT00762411": "Delayed start after placebo period",
    "NCT01428453": "Reciprocal description swap in plasma enzyme inhibition",
    "NCT04053634": "Schedule alone in description",
    "NCT04542057": "Route and frequency alone in description",
    "NCT04770220": "Placebo at one time of day during initial dosing",
}


def cleaned(s):
    return " ".join(s.casefold().split())


def pattern(tests):
    """Count exact reciprocal reassignments using the unique modal description per title."""
    usage = defaultdict(Counter)
    for m in tests:
        for g in m.get("groups", []):
            descr = cleaned(g.get("description", ""))
            if descr:
                usage[cleaned(g["title"])][descr] += 1
    mode = {}
    for title, values in usage.items():
        d, n = values.most_common(1)[0]
        if n >= 2 and 2 * n > sum(values.values()):
            mode[title] = d
    suspicious = []
    for i, t in enumerate(tests, 1):
        code = {
            cleaned(g["title"]): cleaned(g.get("description", ""))
            for g in t.get("groups", [])
        }
        keys = sorted(set(code) & set(mode))
        for j, a in enumerate(keys):
            for b in keys[j + 1 :]:
                if mode[a] != mode[b] and code[a] == mode[b] and code[b] == mode[a]:
                    suspicious.append(i)
    return sorted(set(suspicious))


def discordant(groups):
    flags = []
    for row in groups:
        desc = row.get("description", "").strip()
        if desc and bool(PLACEBO.search(row.get("title", ""))) != bool(
            PLACEBO.search(desc)
        ):
            flags.append(row["id"])
    return flags


def meaning(n, i, j, a):
    if not a.get("pValue"):
        return ""
    if n == RILA and (i, j) in PAPER:
        if Decimal(a["pValue"]) != Decimal(PAPER[(i, j)][1]):
            raise ValueError("Recheck paper mapping")
        return "posterior_from_paper"
    comment = " ".join(v for v in a.values() if isinstance(v, str))
    if POST.search(comment):
        return "probability_language"
    if ONE.search(comment) or a.get("ciNumSides") == "ONE_SIDED":
        return "one_sided"
    return "unflagged"


def audit(n, obj, row, other):
    tests = obj["outcomeMeasuresModule"]["outcomeMeasures"]
    flips = pattern(tests)
    if flips and (int(row.outcome_index) in flips or any(i in flips for i, _ in other)):
        raise ValueError("Arm conflict in a reported comparison " + n)
    if flips != ([8] if n == RILA else []):
        raise ValueError("Recheck source " + n)
    notes = []
    counts = Counter()
    for i, m in enumerate(tests, 1):
        group = m.get("groups", [])
        counts["with_arms"] += bool(group)
        counts["groups"] += len(group)
        counts["no_description"] += sum(
            not x.get("description", "").strip() for x in group
        )
        ids = discordant(group)
        if ids:
            notes.append(str(i))
        for j, a in enumerate(m.get("analyses", []), 1):
            counts["analyses"] += 1
            kind = meaning(n, i, j, a)
            if not kind:
                continue
            counts["p_fields"] += 1
            if kind == "unflagged":
                continue
            counts[kind] += 1
            if int(row.outcome_index) == i and row.analysis_index == str(j - 1):
                counts["primary_flagged"] += 1
                if row.p:
                    raise ValueError("Flagged value used as P " + n)
            if (i, str(j - 1)) in other:
                counts["context_flagged"] += 1
    if discordant(obj["adverseEventsModule"]["eventGroups"]):
        notes.append("SAE")
    if bool(notes) != (n in EXPLANATIONS):
        raise ValueError("New arm discrepancy " + n + " " + str(notes))
    return {
        "trial": n,
        "measures": len(tests),
        **{
            k: counts[k]
            for k in (
                "with_arms",
                "groups",
                "no_description",
                "analyses",
                "p_fields",
                "posterior_from_paper",
                "probability_language",
                "one_sided",
                "primary_flagged",
                "context_flagged",
            )
        },
        "arm_review": "|".join(notes),
        "reason": EXPLANATIONS.get(n, ""),
        "reciprocal": "|".join(map(str, flips)),
    }


def reconcile(tests):
    if pattern(tests) != [8]:
        raise ValueError("Unexpected registry change")
    rows = []
    for (i, j), (endpoint, value) in sorted({**ACTIVE, **PAPER}.items()):
        u = tests[i - 1]
        a = u["analyses"][j - 1]
        assert a["pValue"] == value and a["ciPctValue"] == "95"
        right = (i, j) in PAPER
        rows.append(
            {
                "index": i,
                "analysis": j,
                "endpoint": endpoint,
                "active_delta": a["paramValue"],
                "posted_low": a["ciLowerLimit"],
                "posted_high": a["ciUpperLimit"],
                "p_field": value,
                "interpretation": "posterior probability" if right else "nominal P",
            }
        )
    return pd.DataFrame(rows)


def run(write, live=False):
    reports = []
    for s in PROJECTS:
        root = therapy(s)
        a = pd.read_csv(root / "adjudicated.csv", keep_default_na=False, dtype=str)
        subset = pd.read_csv(root / "secondary.csv", keep_default_na=False, dtype=str)
        pins = pd.read_csv(
            root / "results_hashes.csv", keep_default_na=False
        ).set_index("trial")
        findings = []
        for row in a.itertuples():
            n = row.trial
            if sha(ROOT / "results" / (n + ".json")) != pins.loc[n, "sha256"]:
                raise ValueError("Hash mismatch")
            result = local(n, "results")
            more = subset.loc[subset.trial.eq(n)]
            context = [(int(r.outcome_index), r.analysis) for r in more.itertuples()]
            findings.append(audit(n, result, row, context))
            if n == RILA:
                tests = result["outcomeMeasuresModule"]["outcomeMeasures"]
                save(root / "interpretation.csv", reconcile(tests), write)
                if live:
                    import requests

                    response = requests.get(
                        "https://clinicaltrials.gov/api/v2/studies/" + n,
                        timeout=(15, 60),
                    )
                    response.raise_for_status()
                    actual = response.json()["resultsSection"]["outcomeMeasuresModule"][
                        "outcomeMeasures"
                    ]
                    if tests != actual:
                        raise ValueError(
                            "Public outcome record differs from frozen record"
                        )
        report = pd.DataFrame(findings)
        save(root / "field_audit.csv", report, write)
        reports.append(report)
    all_rows = pd.concat(reports)
    if len(all_rows) != all_rows.trial.nunique() or len(all_rows) != 50:
        raise ValueError("Scope")
    print(all_rows.sum(numeric_only=True).to_string())
    print(
        all_rows[all_rows.arm_review.ne("")][
            ["trial", "arm_review", "reciprocal"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--live", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.write, args.live)
