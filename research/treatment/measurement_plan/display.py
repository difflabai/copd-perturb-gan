"""Build the phone-readable report and standalone spreadsheets from verified tables."""

import argparse
import json
import re
from collections import Counter

import pandas as pd

from combine import concatenate
from common import HERE, LABELS, REPO, SLUGS, load, publish

DEST = REPO / "docs/comparisons"
DISEASES = ["copd", "osteo", "alz"]
MISSING = {
    "Verify exposure": "Check the amount of free drug in blood.",
    "Check drug identity": "Check which form of the medicine was tested.",
    "Repeat existing levels": "Repeat readings at the same levels.",
    "Add a second level": "Measure a second drug level twice.",
    "Add a second level and repeat the first": "Measure a second drug level twice and repeat the first.",
    "Add two levels": "Measure two new drug levels twice each.",
}
TYPES = {
    "copd": "lung cancer cells",
    "osteo": "a blood cell line used to study bone breakdown",
    "alz": "neural precursor cells",
}
SUPPORT = {
    "strict": "Two labs measured growth near these levels.",
    "all": "Both labs had growth data, with some incomplete records.",
    "one lab": "One lab had growth data.",
}
METHODS = {
    "ParticleGAN 22": "ParticleGAN run 1",
    "ParticleGAN 251": "ParticleGAN run 2",
    "Median": "the median",
    "Mean": "the mean",
    "Direct ridge": "regression using measured data",
    "Full ridge": "regression using all inputs",
}


def fmt(v):
    return f"{v:.7g}"


def pretty(s):
    return s[:1].upper() + s[1:]


def plural(n, word):
    return f"{int(n)} {word}" + ("" if int(n) == 1 else "s")


def status(r):
    if (
        not re.fullmatch("CHEMBL[0-9]+", r.key)
        or r.link != f"https://difflabai.github.io/{SLUGS[r.disease]}/#drug-{r.key}"
    ):
        raise ValueError("Unexpected result link")
    tags = []
    warning = ""
    plan = ""
    other = ""
    detail = r.reason
    more = []
    original = "Original comparison · " + MISSING[r.missing]
    if pd.notna(r.minimum):
        original += f" Completing the record at the original levels needs {plural(r.minimum, 'new plate reading')}."
    else:
        tags.append("blood")
        n = int(r.reviews_for_parent)
        if n > 1:
            detail += f" The same medicine needs review in {n} projects."
        if r.missing == "Verify exposure":
            if r.wells_pairs > 0:
                more.append(
                    "Two lab levels are available if the exposure fits. No pair cleared both checks even under the earlier generous limits."
                )
            else:
                more.append(
                    "A better blood estimate alone would still leave us short of two usable readings under the earlier limits."
                )
    title = MISSING[r.missing]
    if r.planned:
        tags.append("plan")
        plan = (
            f"Earlier plan · {fmt(r.plan_low)} and {fmt(r.plan_high)} µM. "
            + SUPPORT[r.support]
        )
        if r.shared_plan > 1:
            tags.append("shared")
            plan += f" The same two levels occur in {int(r.shared_plan)} projects."
        if pd.notna(r.low):
            plan += (
                " The model comparison uses different levels."
                if not r.same_plan
                else " Both questions use the same levels."
            )
        title = "Two lower levels have supporting growth data."
    if r.changes_list:
        tags.append("earlier")
        more.append(
            "This medicine could affect an earlier model comparison. Its result remains unknown."
        )
    if pd.notna(r.references):
        tags.append("other")
        count = int(r.references)
        fields = f"The model comparison asks about {fmt(r.low)} and {fmt(r.high)} µM. Both levels had repeats in {count} other cell types."
        if r.direct_open:
            fields += f" We need {plural(r.new, 'new reading')} in {TYPES[r.disease]} to complete this record."
        else:
            fields += f" A recorded miss rules out this pair if kept. {plural(r.new, 'more reading')} would still be needed to complete the record."
        more.append(fields)
        if r.all_miss:
            tags.append("repeated")
            more.append(
                "At least two plates and the combined result missed both gene targets at one level."
            )
        if r.pg_difference and r.direct_open:
            tags.append("first")
            title = "One of the 29 first tests."
            detail = f"The methods chose different drugs. A first reading in {TYPES[r.disease]} at {fmt(r.low)} µM could rule out this pair. A full pass would take three more readings."
            if r.under_peak:
                tags.append("four")
                detail += " Two nearby growth readings fit the earlier estimate without a warning."
        elif r.pg_difference:
            title = "A previous miss already rules out this pair."
            detail = "The methods disagree here. Keeping all existing measurements means this pair cannot meet the four-part gene test. Other levels could give a different result."
        if r.warning:
            warning = (
                "Nearby growth test raised a warning. Keep this as a model check only."
            )
        elif not r.under_peak:
            more.append(
                "We lack two distinct growth results within the earlier blood limit that meet all conditions at nearby levels."
            )
        if not pd.isna(r.which):
            more.append(
                "Selected by "
                + ", ".join(METHODS[k] for k in r.which.split(" | "))
                + "."
            )
        else:
            more.append("Outside all six top tens in this comparison.")
        if r.cheapest_new < r.new:
            more.append(
                f"A different pair would save {plural(r.new - r.cheapest_new, 'reading')}, but a previous miss would already rule it out."
            )
        if not r.same_plan and r.plan_matches:
            more.append(
                "A different pair in the same archive exactly matches the earlier plan."
            )
    else:
        more.append(
            {
                "no repeated common pair": "Within 1.25 µM the required set of cell types lacks repeated readings at two common levels.",
                "no pair under peak": "We found two repeated levels across cell types only above the earlier estimate.",
                "need verified peak": "Matching levels exist, but the reference blood amount is unverified.",
            }[r.gap]
        )
    if pd.notna(r.assessment) and not r.planned:
        more.append(
            "An earlier exposure review left the proposed levels on hold. They remain outside the 32 retained plans."
        )
    if pd.notna(r.separate):
        other = f"Separate lab study at {fmt(r.test_level)} µM · {r.separate}."
        if r.result_known and r.disease != "osteo":
            other += f" {r.later}."
        if pd.notna(r.observed_signal) and r.observed_signal:
            tags.append("signals")
        if pd.isna(r.within_estimate):
            other += " No usable lower blood estimate."
        elif r.within_estimate:
            other += " This level fits the earlier blood estimate."
        else:
            other += " This level exceeds the earlier blood estimate."
    if pd.notna(r.free_peak) and r.missing != "Check drug identity":
        more.append(
            f"Earlier lower estimate of free drug in blood · {fmt(r.free_peak)} µM. The concentration in the affected tissue is unknown."
        )
    if r.retained_levels > 0:
        tags.append("archive")
        amounts = f"{fmt(r.retained_upper_uM)} µM"
        if r.retained_levels == 2:
            amounts = f"{fmt(r.retained_lower_uM)} and " + amounts
        if r.already_missed:
            tags.append("skip")
            if r.required_repeat_miss:
                tags.append("strict")
                finding = "At least two plates and their combined result missed both gene targets at a required level."
            elif r.key in {"CHEMBL29", "CHEMBL24828"} and r.disease == "alz":
                finding = "One plate stood out, but the change did not repeat. Changing which plate came first made no difference."
            else:
                finding = "An existing reading missed both gene targets. A fresh test could disagree."
            line = (
                f"Keeping the old results at {amounts} rules out a pass for this test. "
                + finding
            )
            if pd.isna(r.pg_difference) or not r.pg_difference:
                title = "Set aside this test if we keep the old readings."
                detail = line
            if r.flexible_records < r.full_records:
                more.append(
                    f"Covering a different pair at {fmt(r.flexible_lower_uM)} and {fmt(r.flexible_upper_uM)} µM would save one reading. That pair also missed."
                )
        else:
            line = f"One lung sample at {amounts} cleared both gene targets. Five of six checks accounting for smoking history pointed the other way. The result lacks a repeat."
        if "first" in tags:
            line += " The proposed model test uses different levels. It still needs its first reading."
        if pd.notna(r.pg_difference) and r.pg_difference:
            archive = "Earlier levels · " + line
        else:
            archive = ""
        more.append(
            "Individual samples can add measurements that were missing from the original combined results. Other levels may behave differently."
        )
    else:
        archive = ""
    if pd.notna(r.follow_up):
        tags.append("updated")
        title = r.follow_up
        detail = r.still_needed
        original = "Original hold · We lacked a usable estimate of free drug in blood."
        how = (
            "Measured free peaks"
            if r.peak_basis == "measured free"
            else "Free peaks estimated from total amounts"
        )
        more = [
            f"{how} ranged from {fmt(r.min_peak_uM)} to {fmt(r.max_peak_uM)} µM. {int(r.cover_pair)} of {int(r.primary_peaks)} group summaries covered a pair.",
            "Lowest tested amount · "
            + fmt(r.lowest_lab_uM)
            + " µM. We still lack a matching measurement in the affected tissue.",
            "These are separate checks using individual lab samples. The original screen and model lists are unchanged.",
        ]
    if not tags and title == MISSING[r.missing]:
        more.append("An incomplete experiment gives no verdict on treatment benefit.")
    return {
        "name": pretty(r.name),
        "key": r.key,
        "inchikey": r.inchikey,
        "disease": r.disease,
        "tags": tags,
        "status": title,
        "detail": detail,
        "plan": plan,
        "warning": warning,
        "other": other,
        "original": original,
        "archive": archive,
        "notes": more,
    }


def bars(items):
    top = items[0][1]
    return "\n".join(
        f'<div class="statline"><span>{label}</span><b>{n:,}</b></div><div class="track" aria-hidden="true"><i class="{style}" style="width:{100 * n / top:.5f}%"></i></div>'
        for label, n, style in items
    )


def detail(n, phrase, body):
    return (
        f'<div class="reason"><div>{n}<small>{phrase}</small></div><p>{body}</p></div>'
    )


def display(check):
    g = load(HERE / "gaps.csv")
    updates = load(HERE / "updates.csv")
    peaks = load(HERE / "peak_checks.csv")
    levels = load(HERE / "lab_levels.csv")
    g = g.merge(
        updates,
        how="left",
        on=["disease", "key", "name", "inchikey"],
        validate="one_to_one",
    )
    changed = g[g.follow_up.notna()]
    if (
        len(updates) != 5
        or len(changed) != 5
        or not changed.missing.eq("Verify exposure").all()
        or changed.pg_difference.eq(True).any()
    ):
        raise ValueError("Exposure joins")
    reuse = concatenate("reuse")
    reuse_levels = concatenate("reuse_levels")
    reuse_stats = load(HERE / "reuse_summary.csv")
    g = g.merge(reuse, how="left", on=["disease", "key", "name"], validate="1:1")
    if not g.minimum.notna().equals(g.full_records.notna()) or not g.minimum.equals(
        g.full_records
    ):
        raise ValueError("Technical counts")
    if (
        len(reuse),
        len(reuse_levels),
        reuse.already_missed.sum(),
        reuse.required_repeat_miss.sum(),
        reuse.all_levels_repeat_miss.sum(),
        reuse.full_records.sum(),
        reuse.maximum.sum(),
        reuse.cautious_maximum.sum(),
        reuse.first_round.sum(),
        reuse.flexible_records.sum(),
    ) != (552, 265, 136, 75, 55, 1950, 1663, 1820, 416, 1947):
        raise ValueError("Update reuse text")
    oth = load(HERE / "other_results.csv")
    m = load(HERE / "materials.csv")
    rankings = concatenate("predictions")
    orders = concatenate("order")
    f = orders[orders.panel.eq("in range")]
    replay = concatenate("replay")
    reviews = load(HERE / "reviews.csv")
    decisions = load(HERE / "decisions.csv")
    differences = load(HERE / "differences.csv")
    choices = g[g.pg_difference.eq(True)]
    first = choices[choices.direct_open.eq(True)]
    if (
        not first.new.eq(4).all()
        or len(first) != 29
        or len(choices) != 42
        or len(g) != 710
        or g.key.nunique() != 459
        or len(decisions) != 1051
    ):
        raise ValueError("Revise the comparison text")
    if (
        len(f),
        f.full.sum(),
        f.fixed.sum(),
        f.ways.sum(),
        f.minimum.sum(),
        f.maximum.sum(),
        f.hit.sum(),
        f.shared.gt(0).sum(),
    ) != (236, 1314, 239, 2429, 239, 241, 1, 204):
        raise ValueError("Replay drift")
    if (
        len(reviews) != 96
        or len(m) != 26
        or len(differences) != 18
        or len(rankings) != 138
        or len(g[g.planned.eq(1)]) != 32
    ):
        raise ValueError("Wrong panel")
    records = [status(r) for r in g.itertuples()]
    records.sort(
        key=lambda v: (
            "four" not in v["tags"],
            "first" not in v["tags"],
            "plan" not in v["tags"],
            v["name"].lower(),
            v["disease"],
        )
    )
    tags = Counter(k for v in records for k in v["tags"])
    if tags != Counter(
        first=29,
        four=4,
        shared=11,
        plan=32,
        earlier=45,
        signals=7,
        repeated=9,
        other=138,
        blood=158,
        updated=5,
        archive=137,
        skip=136,
        strict=75,
    ):
        raise ValueError(str(tags))
    page = (HERE / "report.html").read_text()
    cells = ""
    for d in [*DISEASES, None]:
        z = g if d is None else g[g.disease.eq(d)]
        n = z.pg_difference.eq(True)
        budget = [
            z.references.notna().sum(),
            n.sum(),
            (n & z.direct_open.eq(True)).sum(),
        ]
        cells += (
            ("<tfoot>" if d is None else "")
            + '<tr><th scope="row">'
            + ("Total" if d is None else LABELS[d])
            + "</th>"
            + "".join(f"<td>{v}</td>" for v in budget)
            + "</tr>"
            + ("</tfoot>" if d is None else "")
        )
    cells = cells.replace("<tfoot>", "</tbody><tfoot>")
    table = (
        '<table aria-label="Steps to identify first tests by disease"><thead><tr><th scope="col">Disease</th><th scope="col">Can rank</th><th scope="col">Picks differ</th><th scope="col">Test first</th></tr></thead><tbody>'
        + cells
        + "</table>"
    )
    summaries = bars(
        [
            ("With data in other cell types", len(rankings), ""),
            ("Where the methods disagree", len(choices), ""),
            ("Still need a first reading", len(first), "last"),
        ]
    )
    history = bars(
        [
            ("Full lab record", int(f.full.sum()), ""),
            ("Stop after a miss", int(f.fixed.sum()), "last"),
        ]
    )
    needs = (
        detail(
            "415",
            "Two new levels",
            "No usable readings at the levels we need. Start with one reading before asking for repeats.",
        )
        + detail(
            "93",
            "A second level",
            "We can keep one measured level. Only one of these 93 can still pass if we keep its old readings.",
        )
        + detail(
            "44",
            "Repeats only",
            "Both levels were measured. More readings would fill out the records. All 44 already missed the gene target.",
        )
        + detail(
            "158",
            "Review the records",
            "152 initially lacked a usable blood estimate. Six others need a check of the exact form of the drug.",
        )
    )
    other = (
        detail(
            "COPD",
            "156 matches",
            '<strong>Three had high airway cell growth in both donors.</strong> Leflunomide and nabumetone repeated with a fresh supply. We lack a usable blood estimate for either parent drug. Metolazone did not repeat. Growth alone cannot tell us whether people breathe better. <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/">Airway study</a>',
        )
        + detail(
            "Osteoporosis",
            "34 matches",
            '<strong>Leflunomide appeared on the published shortlist.</strong> The study used mouse cells. Individual readings for the other 33 were unavailable. We cannot treat those entries as failures, or count the two studies as proof the drug helps either disease. <a href="https://www.mdpi.com/2227-9059/10/2/426">Bone study</a>',
        )
        + detail(
            "Alzheimer’s",
            "132 matches",
            '<strong>Three statins met both early checks in neurons.</strong> Atorvastatin, lovastatin and simvastatin changed a form of tau while preserving the cell energy signal. The tested level was over 1,600 times the earlier estimate for each. The test cannot show whether memory improved. <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC6414424/">Neuron study</a>',
        )
    )
    for key, part in {
        "BUDGET": table,
        "BARS": summaries,
        "REPLAY": history,
        "SAVINGS": bars(
            [
                ("Complete every record", 1950, ""),
                ("Keep only repeated misses", 1820, ""),
                ("Keep every miss", 1663, "last"),
            ]
        ),
        "GAPS": needs,
        "OTHER": other,
        "JSON": json.dumps(
            records, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).replace("<", "\\u003c"),
        "SCRIPT": (HERE / "search.js").read_text(),
    }.items():
        if page.count("@@" + key + "@@") != 1:
            raise ValueError(key)
        page = page.replace("@@" + key + "@@", part)
    if re.search("@@[A-Z]+@@", page):
        raise ValueError("Missing text")
    publish(DEST / "index.html", page, check)
    batch = first[
        [
            "disease",
            "key",
            "name",
            "family",
            "low",
            "high",
            "references",
            "free_peak",
            "warning",
            "under_peak",
            "which",
            "changes_list",
            "planned",
            "plan_low",
            "plan_high",
            "link",
        ]
    ].copy()
    batch["first_plate_readings"] = 1
    batch["maximum_plate_readings"] = 4
    batch["purpose"] = "Compare the models. No treatment inference."
    batch = batch.rename(
        columns={
            "low": "first_level_uM",
            "high": "other_level_uM",
            "free_peak": "earlier_estimate_uM",
            "under_peak": "two_growth_readings_in_range_without_warning",
            "plan_low": "separate_plan_low_uM",
            "plan_high": "separate_plan_high_uM",
        }
    )
    for label, data in {
        "comparisons": g,
        "updates": updates,
        "reuse": reuse,
        "reuse-levels": reuse_levels,
        "reuse-summary": reuse_stats,
        "peak-checks": peaks,
        "lab-levels": levels,
        "replay": replay,
        "orders": orders,
        "reviews": reviews,
        "other-results": oth,
        "materials": m,
        "differences": differences,
        "rankings": rankings,
        "first-tests": batch,
    }.items():
        publish(DEST / (label + ".csv"), data, check)
    print("Checked", len(records), "rows and", len(first), "first tests")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    display(p.parse_args().check)
