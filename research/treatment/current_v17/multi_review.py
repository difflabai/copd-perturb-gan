"""Adjudicate registered contrasts only after the selection and scores are locked."""

import argparse
import re
import sys
from decimal import Decimal
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from trial_effects.verdict import decision

from multi_collect import directory, entry, inputs, reg, snapshot
from multi_screen import screen_hash

HERE = Path(__file__).resolve().parent
BASE = HERE / "multi"
HIGHER = {
    "00857649",
    "01324518",
    "02240693",
    "02615002",
    "03367403",
    "03518073",
    "03817684",
    "04619420",
}
# Primary effect with placebo entered first. Registry group ID order alone is not direction.
INVERSE = {"03114657"}
NOTES = {
    "00112437": "Serious events are for years 1–2 together. Density at month 12. First dose is 3 mg.",
    "00132730": "The extra usual-care regimen is not a matching comparison. No designated test located.",
    "00168831": "No serious-event denominator in the adverse event group. Do not import a different denominator.",
    "00168844": "No serious-event denominator in the adverse event group. Do not import a different denominator.",
    "00348140": "Full population, not a genetic subgroup.",
    "00359944": "Registry changes without a designated test.",
    "00594568": "Randomized period only. Worse scores are higher. Use the reported test with direction from arm values.",
    "00680953": "Incident or worsening vertebral fracture. Hazard ratio and percent affected are different measures.",
    "00792805": "At week 12 placebo has not yet crossed over.",
    "00824382": "First arm is 5 µg. The 2 µg arm is later in the protocol.",
    "00917150": "No designated 24-month test located.",
    "00949975": "Protocol group 1 received twice 30 mg per administration. The first results column is the smaller dose.",
    "01045161": "Part A only. Do not mix in extension safety groups.",
    "01218126": "Outside the ranking. Last eligible walk assessment.",
    "01324518": "The 3-month per-protocol values lack a matched test. A publication reports a different repeated-measures population over 12 weeks.",
    "01387230": "One active arm is split into two doses in results. Keep 125 µg as the highest fixed dose and show 62.5 separately.",
    "01706536": "The test of the highest amount lists only one group. Do not count it as a placebo comparison.",
    "01739348": "Part I only. No participants analyzed in the 60 to 40 mg group. Use P for the other two. Intervals are 97.51%.",
    "01767311": "Posterior probability for a different amount and threshold. No matched two-sided comparison for the first arm.",
    "01803607": "No matched superiority test located.",
    "01992159": "One-sided intervals and one-sided comparisons. Do not turn them into two-sided tests.",
    "02014467": "Use the designated density difference, not the second analysis.",
    "02138916": "The protocol labels A and B do not map unambiguously to amounts. Neither passes. No dose assigned to the primary.",
    "02155660": "The protocol labels A to C do not map unambiguously to amounts. None passes. No dose assigned to the primary.",
    "02240693": "Use this trial alone. Neither the four separate amounts nor the pooled arm passes. The protocol does not tie dose numbers to amounts.",
    "02615002": "No matched test for this dose and population. Do not select subgroups.",
    "02880956": "Week 96 mean differences only. Omit standardized effects and earlier visits.",
    "03034967": "Outside the ranking. A 90% posterior interval does not meet the rule.",
    "03114657": "Stopped early. Positive contrast favors treatment here. Only 12 versus 15 contributed at week 77. Published lower limit is zero.",
    "03289143": "Reported P values with direction from the displayed arm means. Double-blind period only.",
    "03345407": "95% posterior interval as in the original screen. The 12.5 µg group in results is outside the protocol list.",
    "03367403": "Monotherapy only. Overall adverse event collection may extend past week 76.",
    "03518073": "95% credible interval for the modelled ratio of decline. A smaller ratio favors treatment.",
    "03817684": "No matched test found for the specified memory score.",
    "04072887": "Use the reported P values. Listed intervals are 90%.",
    "04456673": "Reported adjusted difference in rates. This is not the ratio from the paper.",
    "04535986": "First 24 weeks for serious events. The FEV1 measurement is at 12 weeks.",
    "04701983": "Every two weeks is the first intervention. The results table lists every four weeks earlier.",
}
REVIEW_FILES = [
    "direct_trials/review.csv",
    "direct_trials/reported.csv",
    "other_trials/review.csv",
    "other_trials/event_review.csv",
    "matched_trials/effects.csv",
    "hidden_measures/review.csv",
]


def review():
    items = {}
    for line in (BASE / "arms.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        suffix, active, control, measure, time, amounts = line.split("|")
        n = "NCT" + suffix
        if n in items:
            raise ValueError(n)
        a = active.removeprefix("?")
        if (
            len(set(a + control)) != len(a) + 1
            or len(a) != len(amounts.split(","))
            or not (a + control).isdigit()
        ):
            raise ValueError(line)
        items[n] = (
            active.startswith("?"),
            list(map(int, a)),
            int(control),
            measure,
            time,
            amounts,
        )
    return items


def prior_review(d):
    folder = directory(d).parents[1]
    sets = {
        x: set(re.findall(r"NCT[0-9]{8}", (folder / x).read_text()))
        for x in REVIEW_FILES
    }
    return lambda k: "|".join(path for path, data in sets.items() if k in data)


def cited(s):
    if s.isnumeric():
        return "https://pubmed.ncbi.nlm.nih.gov/" + s + "/"
    if s.startswith("PMC"):
        return "https://pmc.ncbi.nlm.nih.gov/articles/" + s + "/"
    if not s.startswith("https://www.accessdata.fda.gov/"):
        raise ValueError(s)
    return s


def position(m, suffix, a, c):
    ids = {f"OG{a:03d}", f"OG{c:03d}"}
    x = [
        (i, comp)
        for i, comp in enumerate(m.get("analyses", []))
        if set(comp["groupIds"]) == ids
    ]
    if suffix == "01218126":
        x = [(i, t) for i, t in x if 6 <= i <= 8]
    if suffix == "02880956":
        x = [
            (i, t)
            for i, t in x
            if i in [18, 20, 22] and t["groupDescription"] == "Week 96"
        ]
    if suffix == "02014467":
        x = [(i, t) for i, t in x if i == 0]
    if len(x) > 1:
        raise ValueError("Multiple analyses " + suffix)
    return x[0] if x else ("", {})


def comparison(family, trial, m, a, c, values, external):
    suffix = trial[3:]
    index, g = position(m, suffix, a, c)
    if (trial, a) in external and g:
        raise ValueError("Registry test available")
    estimate = low = high = p = other = kind = citation = additional = ""
    method = g.get("statisticalMethod", "")
    source = "no matching test"
    if (trial, a) in external:
        u = external.pop((trial, a))
        estimate, low, high, p = u.estimate, u.lower, u.upper, u.p
        citation = cited(u.source)
        source = "matched report"
        additional = u.notes
        if low:
            kind = "confidence"
    elif g:
        source = "registry"
        p = g.get("pValue", "").replace(" ", "")
        estimate = g.get("paramValue", "")
        lo = g.get("ciLowerLimit", "")
        hi = g.get("ciUpperLimit", "")
        coverage = g.get("ciPctValue", "")
        sides = g.get("ciNumSides", "TWO_SIDED")
        if suffix == "01767311":
            other = estimate + "% posterior probability"
            estimate = ""
        elif not estimate:
            if suffix not in {"01778062", "00594568", "03289143"}:
                raise ValueError("Missing contrast " + suffix)
            estimate = str(Decimal(values[0]) - Decimal(values[1]))
            source = "registry test and arm difference"
        if sides != "TWO_SIDED":
            if suffix != "01992159":
                raise ValueError("Unexpected sides")
            other = f"one-sided P {p}, lower {lo}"
            p = ""
        elif lo or hi:
            if not (lo and hi):
                raise ValueError(trial + " incomplete interval")
            credible = suffix in {"03034967", "03345407", "03518073"}
            if coverage == "95":
                low, high = lo, hi
                kind = "credible" if credible else "confidence"
            else:
                other = f"{coverage}% [{lo}, {hi}]"
    order = "placebo" if suffix in INVERSE else "active"
    ratio = (
        family in {"rate", "fracture"} and suffix != "04456673"
    ) or suffix == "03518073"
    scale = "ratio" if ratio else "difference"
    favors = (
        "higher"
        if family in {"density", "fev1", "walk"} or (suffix in HIGHER and not ratio)
        else "lower"
    )
    y = decision(
        favors=favors,
        scale=scale,
        order=order,
        estimate=estimate,
        low=low,
        high=high,
        two_sided_p=p,
    )
    return {
        "outcome": y,
        "favors": favors,
        "scale": scale,
        "first_in_estimate": order,
        "estimate": estimate,
        "lower95": low,
        "upper95": high,
        "interval": kind,
        "p": p,
        "other_statistic": other,
        "source": source,
        "citation": citation,
        "analysis_index": index,
        "method": method,
        "note": " ".join(x for x in (NOTES.get(suffix, ""), additional) if x),
    }


def pair(keys, source):
    return [source.get(h, "") for h in keys]


def safety(n, events, a, c):
    alternate = {
        "NCT00676052": {0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 0},
        "NCT02240693": {5: 4},
    }
    indices = [alternate.get(n, {}).get(i, i) for i in (a, c)]
    groups = [events[j] for j in indices]
    if any(x["id"] != f"EG{j:03d}" for x, j in zip(groups, indices, strict=True)):
        raise ValueError("Event group IDs")
    counts = [v["seriousNumAffected"] for v in groups]
    nums = [v.get("seriousNumAtRisk", "") for v in groups]
    if any(a < 0 or (b != "" and a > b) for a, b in zip(counts, nums, strict=True)):
        raise ValueError("Serious event count")
    return {
        "event_groups": "|".join(x["id"] for x in groups),
        "active_serious": counts[0],
        "active_at_risk": nums[0],
        "placebo_serious": counts[1],
        "placebo_at_risk": nums[1],
    }


def results(record, reviewed, external, seen):
    n = record.trial
    unknown, active, c, measure, time, amounts = reviewed[n]
    spec = list(map(int, str(record.active).split("|")))
    if len(active) != len(spec) and n != "NCT01387230":
        raise ValueError(n + " active groups")
    p = entry(n, "protocol")
    idx = record.primary_ordinal - 1
    e = p["outcomesModule"]["primaryOutcomes"][idx]
    if screen_hash(e) != record.measure_sha:
        raise ValueError("Protocol changed")
    r = entry(n, "results")
    tests = r["outcomeMeasuresModule"]["outcomeMeasures"]
    m = tests[idx]

    def simple(v):
        return re.sub("[^a-z0-9]", "", v.lower())

    if m["type"] != "PRIMARY" or simple(m["title"]) != simple(e["measure"]):
        raise ValueError("Measure mismatch")
    if len(m["classes"]) != {"NCT00423085": 3, "NCT01218126": 3, "NCT02880956": 4}.get(
        n, 1
    ):
        raise ValueError(n + " visits")
    block = m["classes"][-1]
    [cat] = block["categories"]
    counts = block["denoms"] if block.get("denoms") else m["denoms"]
    nums = {v["groupId"]: v["value"] for v in counts[0]["counts"]}
    scores = {v["groupId"]: v["value"] for v in cat["measurements"]}
    groups = m["groups"]
    if any(v["id"] != f"OG{i:03d}" for i, v in enumerate(groups)):
        raise ValueError("Outcome group IDs")
    rows = []
    for rank, a in enumerate(active):
        keys = [groups[j]["id"] for j in (a, c)]
        values = pair(keys, scores)
        denominators = pair(keys, nums)
        if "" in values and not (
            n == "NCT01739348" and a == 2 and str(denominators[0]) == "0"
        ):
            raise ValueError(n + " missing arm")
        study = {
            "trial": n,
            "parent": record.parent,
            "name": record.name,
            "status": record.status,
            "source_design": record.source,
            "family": record.family,
            "new_parent": bool(record.new_parent),
            "enrolled": record.enrolled,
            "prior_files": seen(n),
            "measure": measure,
            "time": time,
            "protocol_active": "" if unknown else spec[min(rank, len(spec) - 1)],
            "protocol_placebo": record.placebo,
            "primary_ordinal": idx + 1,
            "first_eligible": (rank == 0 and not unknown),
            "amount_map": "ambiguous" if unknown else "matched",
            "amounts": amounts,
            "amount_index": rank + 1,
            "active_group": a,
            "placebo_group": c,
            "active_value": values[0],
            "placebo_value": values[1],
            "active_n": denominators[0],
            "placebo_n": denominators[1],
            "unit": m["unitOfMeasure"],
        }
        study.update(comparison(record.family, n, m, a, c, values, external))
        study.update(safety(n, r["adverseEventsModule"]["eventGroups"], a, c))
        study["outcome_index"] = idx
        study["registration"] = p["statusModule"]["overallStatus"]
        study["followup_note"] = (
            "Serious events cover years 1 to 2"
            if n == "NCT00112437"
            else (
                "Safety reporting can extend beyond the endpoint"
                if n in ("NCT03367403", "NCT01992159", "NCT04535986", "NCT03345407")
                else "Check registry for collection window"
            )
        )
        study["record"] = "https://clinicaltrials.gov/study/" + n + "?tab=results"
        rows.append(study)
    return rows


def primary(df):
    first = df[df.first_eligible].copy()
    opaque = df[df.amount_map.eq("ambiguous")]
    extra = []
    for n, block in opaque.groupby("trial"):
        if not block.outcome.eq("fail").all():
            raise ValueError("Cannot assume concordance")
        r = block.iloc[0].copy()
        for k in [
            "active_group",
            "active_value",
            "active_n",
            "analysis_index",
            "estimate",
            "lower95",
            "upper95",
            "p",
            "amount_index",
            "interval",
            "event_groups",
            "active_serious",
            "active_at_risk",
        ]:
            r[k] = ""
        r["method"] = ""
        r["source"] = "ambiguous"
        r["outcome"] = "unknown"
        extra.append(r)
    if extra:
        first = pd.concat([first, pd.DataFrame(extra)], ignore_index=True)
    if len(first) != df.trial.nunique() or not first.trial.is_unique:
        raise ValueError("Study count")
    return first.sort_values("trial").reset_index(drop=True)


def run(write):
    snapshot("results", False, False)
    review_map = review()
    papers = pd.read_csv(BASE / "papers.csv", dtype=str, keep_default_na=False)
    external = {(a.trial, int(a.active_group)): a for a in papers.itertuples()}
    if len(external) != len(papers):
        raise ValueError("Duplicate report")
    found = set()
    for d in reg.PROJECTS:
        root = directory(d)
        lookup = prior_review(d)
        rows = []
        for r in inputs(d).itertuples():
            if r.status == "exclude":
                continue
            rows.extend(results(r, review_map, external, lookup))
            found.add(r.trial)
        df = pd.DataFrame(rows)
        main = primary(df)
        reg.save(root / "all_arms.csv", df, write)
        reg.save(root / "trials.csv", main, write)
        print(
            d,
            len(df),
            len(main),
            main.groupby(["status", "outcome"]).size().to_dict(),
            flush=True,
        )
    if external or found != set(review_map):
        raise ValueError("Missing study")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(not p.parse_args().check)
