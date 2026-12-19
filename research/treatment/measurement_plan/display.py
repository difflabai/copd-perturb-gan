"""Build the phone-readable report and standalone spreadsheets from verified tables."""

import argparse
import json
import re
from collections import Counter

import pandas as pd

from budget_page import export as export_budget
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


def explain_choices(value):
    if pd.isna(value):
        return "none of the five lists"
    names = value.split(" | ")
    if len(names) == 5:
        return "all five lists"
    return ", ".join(METHODS[m] for m in names)


def response_panel():
    sides = load(HERE / "joint.csv")
    scores = load(HERE / "same_amounts.csv")
    v = scores[
        scores.panel.eq("in range")
        & scores.subset.eq("all")
        & scores.against.eq("absolute")
    ].set_index(["disease", "rule"])
    if (
        len(sides) != 138
        or not sides.original_first.eq(sides.pg_difference & sides.direct_open).all()
    ):
        raise ValueError("Original tests changed")
    matrix = []
    for d, totals in {
        "copd": (98, 758, 430, 427, 434, 433),
        "osteo": (115, 659, 420, 430, 417, 410),
        "alz": (6, 7, 1, 3, 3, 5),
    }.items():
        q = v.loc[d]
        actual = (
            q.drugs.iloc[0],
            q.comparisons.iloc[0],
            *q.loc[
                ["ParticleGAN 22", "ParticleGAN 251", "Direct ridge", "Full ridge"],
                "credit",
            ].tolist(),
        )
        if actual != totals:
            raise ValueError("Revisit matched comparisons")
        matrix.append(
            '<tr><th scope="row">'
            + LABELS[d]
            + "</th>"
            + "".join(f"<td>{k}</td>" for k in totals[1:])
            + "</tr>"
        )
    tests = sides[sides.either_first].copy()
    if (
        len(tests),
        tests.key.nunique(),
        int(tests.tests_both.sum()),
        int(tests.under_peak.sum()),
        int(tests.warning.sum()),
        int(tests.same_direction.sum()),
    ) != (50, 49, 19, 5, 4, 5):
        raise ValueError("Changed joint selection")
    tests = tests.sort_values(
        ["tests_both", "warning", "two_growth", "same_direction", "disease", "name"],
        ascending=[False, True, False, False, True, True],
    )
    tests["initial_readings"] = 1
    tests["maximum_readings"] = 4
    tests["purpose"] = "Compare rankings only. No treatment inference."
    return sides, tests, "".join(matrix)


def status(r):
    if (
        not re.fullmatch("CHEMBL[0-9]+", r.key)
        or r.link != f"https://difflabai.github.io/{SLUGS[r.disease]}/#drug-{r.key}"
    ):
        raise ValueError("Unexpected result link")
    tags = []
    if r.stage == "one repeat":
        tags.append("onelevel")
    elif r.stage == "single plates":
        tags.append("single")
    elif r.stage == "no level":
        tags.append("absent")
    warning = ""
    plan = ""
    other = ""
    detail = r.reason
    more = []
    if r.stage == "single plates":
        more.append(
            "At the earlier levels, no amount has more than one plate. A single reading cannot establish a repeat."
        )
        if r.all_matched:
            more.append(
                "At every retained amount, a drug from a different family had two follow-up plates. That checks the shortcut. This medicine still needs its own data."
            )
        else:
            more.append(
                "At one or more of these amounts, no drug from a different family had two follow-up plates in range."
            )
    elif r.stage == "one repeat":
        more.append(
            "At least one amount had two or more plates. A complete test needs repeats at two different amounts."
        )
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
                "Original six methods · selected by "
                + ", ".join(METHODS[k] for k in r.which.split(" | "))
                + "."
            )
        else:
            more.append("Outside the original six top tens.")
        if r.cheapest_new < r.new:
            more.append(
                f"A different pair would save {plural(r.new - r.cheapest_new, 'reading')}, but a previous miss would already rule it out."
            )
        if not r.same_plan and r.plan_matches:
            more.append(
                "A different pair in the same archive exactly matches the earlier plan."
            )
    elif pd.isna(r.extra_n):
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
        if pd.notna(r.either_first) and r.either_first:
            line += " The proposed model test uses different levels. It still needs its first reading."
        if (pd.notna(r.pg_difference) and r.pg_difference) or (
            pd.notna(r.either_first) and r.either_first
        ):
            archive = "Earlier levels · " + line
        else:
            archive = ""
        more.append(
            "Individual samples can add measurements that were missing from the original combined results. Other levels may behave differently."
        )
    else:
        archive = ""
    if pd.notna(r.either_first):
        more.append("Revised top ten · " + explain_choices(r.response_picks) + ".")
        if r.either_first:
            tags.append("combined")
            if r.response_first:
                tags.append("new")
            if r.tests_both:
                tags.append("both")
            if r.same_direction:
                tags.append("stable")
            if r.two_growth:
                tags.append("growthboth")
            if r.pg_shift:
                tags.append("shift")
            if r.tests_both:
                title = "One test for both comparisons."
            else:
                title = (
                    "Test for the revised lists."
                    if r.response_first
                    else "Test for the original lists."
                )
            detail = f"Missing gene readings in {TYPES[r.disease]} at {fmt(r.low)} and {fmt(r.high)} µM. "
            if r.same_direction:
                detail += (
                    "The same methods chose this drug before and after the change."
                )
            elif r.tests_both:
                detail += "The methods disagree in both versions. Which ones picked this drug changed."
            else:
                detail += "This pair could change the difference between methods in one version."
            if r.two_growth and r.disease == "osteo":
                detail = "Both regression models chose it in both versions. Neither ParticleGAN run did. Two nearby growth readings fit our blood estimate. We still need both gene tests."
                warning = "Research comparison only. The drug label warns of a possible fracture risk with long-term or high-dose use."
            elif r.two_growth and r.disease == "copd":
                detail += " The two growth readings fit the older estimate, but a comparable blood peak is still missing."
            if r.disease == "alz" and r.key == "CHEMBL109":
                warning = "Model check only. A trial of divalproex in Alzheimer’s found no slowing of decline and reported harm."
            if r.disease == "alz" and r.key == "CHEMBL108":
                detail += " Both revised ParticleGAN runs dropped it from the top ten."
            if r.warning:
                tags.append("flagged")
            more.insert(
                0, "Original top ten · " + explain_choices(r.original_picks) + "."
            )
    if pd.notna(r.extra_n):
        tags.append("extension")
        levels = f"{fmt(r.extra_low)} and {fmt(r.extra_high)} µM"
        support = plural(r.extra_n, "other cell line")
        more.insert(
            0,
            f"The wider check used {support} at both levels. ParticleGAN ranked this medicine {int(r.extra_run1)} and {int(r.extra_run2)} out of {int(r.extra_pool)}. Rankings based on one or two lines changed when we hid data.",
        )
        if r.extra_direct_open:
            tags.append("untested")
            title = "Two amounts still need a first reading."
            detail = f"We found repeated tests in {support} at {levels}. We lack measurements at both levels in {TYPES[r.disease]}."
            if r.retained_levels > 0:
                archive = (
                    "Earlier levels · "
                    + line
                    + " The wider check uses different amounts."
                )
            if r.extra_under_peak:
                tags.append("withgrowth")
                more.append(
                    "Two nearby growth readings fit the older blood estimate without a warning."
                )
            else:
                more.append(
                    "We still need two distinct growth checks within the earlier blood estimate."
                )
            if pd.notna(r.min_free) and r.extra_high > r.min_free:
                warning = "The higher amount exceeds a later blood estimate. Keep this as a model check only."
            elif r.extra_n < 3:
                warning = "Too few other cell lines for our main comparison."
        else:
            tags.append("excluded")
            title = "An earlier reading already fell short."
            detail = f"The wider check used {levels}. With the old readings kept, this pair cannot pass the gene test."
            if r.extra_all_miss:
                detail += " At least two plates missed at one amount."
            if r.key == "CHEMBL325041" and r.disease == "osteo":
                title = "Every method put it first. The gene test says to stop."
                detail = f"All three readings at the lower amount fell short. We can set aside this pair ({levels}) if we keep them."
            if r.extra_warning:
                warning = "Nearby growth readings also raised a warning."
        if r.planned:
            more.append("The earlier plan uses different levels from this wider check.")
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
        "input": input_note(r, tags),
    }


def bars(items):
    top = max(a[1] for a in items)
    return "\n".join(
        f'<div class="statline"><span>{label}</span><b>{n:,}</b></div><div class="track" aria-hidden="true"><i class="{style}" style="width:{100 * n / top:.5f}%"></i></div>'
        for label, n, style in items
    )


def detail(n, phrase, body):
    return (
        f'<div class="reason"><div>{n}<small>{phrase}</small></div><p>{body}</p></div>'
    )


def coverage_panel(decisions):
    def collect(name):
        return pd.concat(
            [load(HERE / "coverage" / d / (name + ".csv")) for d in DISEASES],
            ignore_index=True,
        )

    obs = collect("observed")
    full = obs[obs.comparison.eq("expanded")]
    extra = collect("additional")
    details = collect("gaps")
    sensitivity = collect("sensitivity")
    trials = collect("trials")
    scores = collect("scores")
    ranks = collect("ranks")
    pending = ranks[ranks.comparison.eq("unresolved")]
    external = collect("different_projects")
    matches = load(HERE / "coverage/alz/cegs_order.csv")
    groups = load(HERE / "coverage/alz/cegs_labels.csv")
    if (
        len(full),
        len(extra),
        len(details),
        len(pending),
        len(trials),
        len(external),
        len(matches),
        len(groups),
    ) != (255, 19, 24, 162, 7200, 21, 340, 85):
        raise ValueError("Coverage count")
    if (
        extra.pass_direct.any()
        or extra.pass_generated.any()
        or full.both.any()
        or full.pass_direct.sum() != 1
        or sensitivity.meets.any()
        or not extra.shared_project.all()
        or details.direct_open.sum() != 11
        or details.n.ge(3).sum() != 1
        or details[details.direct_open].new.sum() != 44
    ):
        raise ValueError("Revisit sparse results")
    best = details[details.key.eq("CHEMBL325041")]
    if (
        len(best) != 1
        or not best.warning.all()
        or not best.all_miss.all()
        or int(best.available_low.iloc[0]) != 3
        or not best.filter(regex="^Rank ").eq(1).all().all()
    ):
        raise ValueError("Revisit bortezomib")
    if (
        matches.groupby("measure").unanimous.sum().to_dict()
        != {"raw": 39, "adjusted": 45}
        or matches.groupby("measure").size().ne(170).any()
    ):
        raise ValueError("Revisit neural comparison")
    if (
        not full[full.disease.eq("alz") & full.panel.eq("additional")][
            ["Rank ParticleGAN 22", "Rank ParticleGAN 251"]
        ]
        .le(3)
        .all()
        .all()
    ):
        raise ValueError("Revisit Alzheimer’s ordering")
    parts = []
    for d, expected in zip(
        DISEASES,
        [(45, 108, 112, 123, 0), (36, 121, 122, 122, 0), (4, 7, 7, 10, 0)],
        strict=True,
    ):
        earlier = decisions[decisions.disease.eq(d)]
        old = full[full.disease.eq(d)]
        sizes = (
            int(earlier.previously_in_range.sum()),
            int(old.panel.eq("in range").sum()),
            int(old.n.ge(3).sum()),
            len(old),
            int(old.both.sum()),
        )
        if sizes != expected:
            raise ValueError("Check counts by disease")
        parts.append(
            '<tr><th scope="row">'
            + LABELS[d]
            + "</th>"
            + "".join(f"<td>{i}</td>" for i in [sizes[0], *sizes[2:]])
            + "</tr>"
        )
    table = (
        '<table aria-label="Coverage of the drug comparisons"><thead><tr><th scope="col">Disease</th><th scope="col">Start</th><th scope="col">3+ lines</th><th scope="col">Wider</th><th scope="col">Passed</th></tr></thead><tbody>'
        + "".join(parts)
        + '</tbody><tfoot><tr><th scope="row">Total</th><td>85</td><td>241</td><td>255</td><td>0</td></tr></tfoot></table>'
    )
    bone = (
        trials[trials.disease.eq("osteo")]
        .groupby(["method", "references"])
        .retained_hits.sum()
    )
    pg = [
        int(bone.loc[(m, k)])
        for k in [1, 2]
        for m in ("ParticleGAN 22", "ParticleGAN 251", "Direct ridge")
    ]
    if pg != [119, 119, 136, 144, 176, 176]:
        raise ValueError("Check hidden line results")
    loss = bars(
        [
            ("All available lines · both runs", 200, ""),
            ("Two lines · run 1", pg[3], "last"),
            ("Two lines · run 2", pg[4], "last"),
            ("One line · each run", pg[0], "last"),
        ]
    )
    gain = bars(
        [
            ("Starting comparison", 85, ""),
            ("Three or more other cell lines", 241, "last"),
            ("Including the 14 with less data", 255, ""),
        ]
    )
    files = {
        "extra-drugs": extra,
        "expanded-results": full,
        "expanded-models": scores,
        "expanded-ranks": pending,
        "hidden-lines": sensitivity,
        "additional-gaps": details,
        "neural-groups": groups,
        "neural-order": matches,
        "separate-projects": external,
    }
    return table, gain, loss, files


def plate_panel():
    def table(name):
        return pd.concat(
            [load(HERE / "single_plate" / d / (name + ".csv")) for d in LABELS],
            ignore_index=True,
        )

    g = table("gaps")
    lone = table("single")
    cells = table("groups")
    level = table("levels")
    counts = table("summary")
    only = lone[lone["view"].eq("direct")]
    keys = ["disease", "key"]
    match = only.three_families.gt(0).groupby([only.disease, only.key]).all()
    g = g.join(match.rename("all_matched"), on=keys, validate="1:1")
    limited = level[level.in_range & level["view"].eq("direct")]
    misses = limited[limited.first_miss & limited.two_available]
    check = cells[cells.first_miss & cells.plates.ge(3)]
    if (
        g.stage.value_counts().to_dict()
        != {
            "one repeat": 80,
            "single plates": 57,
            "no level": 415,
            "exposure": 152,
            "identity": 6,
        }
        or not g.all_matched.notna().equals(g.stage.eq("single plates"))
        or check.groupby("disease").size().to_dict()
        != {"alz": 46, "copd": 316, "osteo": 173}
        or len(only) != 78
        or len(match) != 57
        or match.sum() != 17
        or only.three_families.gt(0).sum() != 31
        or len(limited) != 1383
        or len(misses) != 535
        or misses["first two after miss"].eq(True).any()
        or misses["any two after miss"].eq(True).sum() != 6
        or check.later_hits.ge(2).sum() != 6
        or not check[check.later_hits.ge(2)].disease.eq("alz").all()
        or check.two_in_one_label.sum() != 4
        or check.two_in_first_label.sum() != 1
        or check[check.two_in_first_group].name.tolist() != ["belinostat"]
    ):
        raise ValueError("Update first-reading counts")
    return g[keys + ["stage", "all_matched"]], {
        "first-misses": counts,
        "repeat-groups": cells,
        "single-readings": lone,
        "repeat-levels": level,
        "gap-types": g,
    }


def matched_panel():
    def collect(name):
        return pd.concat(
            [load(HERE / "concentration" / d / (name + ".csv")) for d in DISEASES],
            ignore_index=True,
        )

    one = collect("one")
    pairs = collect("pairs")
    pending = collect("pending")
    scores = collect("scores")
    gains = collect("gains")
    single = one[one.original_gap]
    seen = pairs[pairs.pass_direct]
    full = scores[scores.subset.eq("all")]
    basic = ["Median", "Mean", "Direct ridge", "Reference ridge", "Full ridge"]
    with_model = ["ParticleGAN 22", "ParticleGAN 251"]
    without = ["Without CellGemma 22", "Without CellGemma 251"]
    names = [*basic, *with_model, *without, "CellGemma only"]
    pos = seen[["Rank " + m for m in names]].values.tolist()
    if (
        one.groupby("disease").size().to_dict() != {"copd": 50, "osteo": 33, "alz": 7}
        or one.key.nunique() != 79
        or one.pass_direct.any()
        or one.pass_generated.any()
        or len(single) != 80
        or not single.already_missed.all()
        or single.in_retained_plan.sum() != 74
        or single.same_pending_level.sum() != 16
        or one["within training range"].sum() != 45
        or one.shared_project.sum() != 89
        or len(pairs) != 255
        or len(pending) != 162
        or seen.name.tolist() != ["pralatrexate"]
        or not seen.nearby_warning.all()
        or pos != [[1, 2, 2, 2, 2, 2, 2, 2, 2, 20]]
        or not seen.disease.eq("osteo").all()
        or not full[full.method.isin(names)]
        .groupby(["disease", "comparison"])
        .size()
        .eq(len(names))
        .all()
        or full.unresolved.any()
        or gains.clears.any()
    ):
        raise ValueError("Update exact-concentration results")
    for d in DISEASES:
        verdict = json.loads((HERE / "concentration" / d / "decision.json").read_text())
        if any(verdict.values()):
            raise ValueError("Reconsider model choice")
    return {
        "one-amount": one,
        "gemma-pairs": pairs,
        "gemma-gaps": pending,
        "gemma-scores": scores,
        "gemma-gains": gains,
        "gemma-overlap": collect("overlap"),
        "gemma-slots": collect("pending_counts"),
    }


def support_panel(g):
    def collect(name):
        return pd.concat(
            [load(HERE / "support" / d / (name + ".csv")) for d in DISEASES],
            ignore_index=True,
        )

    keys = ["disease", "key", "name"]
    idx = load(HERE / "support/index.csv")
    extra = collect("extra")
    plans = collect("plan")
    pending = pd.concat(
        [load(HERE / "concentration" / d / "pending.csv") for d in DISEASES],
        ignore_index=True,
    )
    target = idx[idx.minimum.eq(4)]
    pl = idx[idx.plan_low.notna()]
    subset = plans[plans.n.notna()].copy()
    subset = subset.groupby(keys + ["comparison"], as_index=False).agg(
        near_low=("pert_dose", "min"),
        near_high=("pert_dose", "max"),
        near_n=("n", "min"),
    )
    if (
        idx.status.value_counts().to_dict()
        != {
            "two levels": 162,
            "one level": 96,
            "no matching line": 294,
            "identity or exposure": 158,
        }
        or len(target) != 415
        or target.below_training.sum() != 314
        or target.fits_two_in_range.sum() != 85
        or target.status.value_counts().to_dict()
        != {"two levels": 84, "one level": 37, "no matching line": 294}
        or idx.loc[idx.status.eq("no matching line"), "any_plates"].gt(0).sum() != 3
        or len(extra) != 59
        or idx.new_one.sum() != 59
        or extra.target_plates.sum() != 20
        or extra.within_training.sum() != 31
        or extra.n.ge(3).sum() != 55
        or not extra.target_plates.isin([0, 1]).all()
        or extra.single_direct_above.eq(True).any()
        or extra.single_generated_above.eq(True).any()
        or not extra.single_direct_above.notna().equals(extra.target_plates.eq(1))
        or not idx.loc[idx.status.eq("one level"), "at_one_uM"].notna().all()
        or idx.loc[idx.status.eq("one level"), "levels"].eq(2).sum() != 12
        or idx.loc[idx.status.eq("one level"), "earlier_one"].sum() != 37
        or len(pl) != 32
        or pl.plan_in_range.sum() != 4
        or len(pl[pl.plan_shared_lines.ge(3)]) != 1
        or not pl[pl.plan_in_range.eq(True)].disease.eq("copd").all()
        or len(plans) != 70
        or plans.target_plates.sum() != 0
        or plans.n.notna().sum() != 8
        or len(subset) != 4
        or subset.set_index("name").near_n.to_dict()
        != {"imatinib": 11, "baricitinib": 7, "nevirapine": 4, "thalidomide": 9}
        or subset[subset.comparison.eq("earlier test plan")].name.tolist()
        != ["imatinib"]
        or len(pending) != 162
        or len(pending.merge(idx[idx.paired], on=keys, validate="1:1")) != 162
    ):
        raise ValueError("Check other-cell support")
    cols = [
        "status",
        "train_min",
        "train_max",
        "new_one",
        "levels",
        "at_one_uM",
        "one_in_range",
        "below_training",
        "fits_two_in_range",
        "plan_in_range",
        "references_at_one",
        "plan_shared_lines",
        "any_plates",
    ]
    notes = idx[keys + cols].rename(columns={"status": "available_input"})
    notes = notes.merge(
        extra[keys + ["target_plates", "pert_dose"]],
        on=keys,
        how="left",
        validate="1:1",
    )
    notes = notes.merge(subset, on=keys, how="left", validate="1:1")
    if not notes.new_one.equals(notes.target_plates.notna()) or not notes.loc[
        notes.new_one, "at_one_uM"
    ].equals(notes.loc[notes.new_one, "pert_dose"]):
        raise ValueError("Different amounts")
    g = g.merge(
        notes.drop(columns=["comparison", "pert_dose"]),
        on=keys,
        how="left",
        validate="1:1",
    )
    if (
        g.available_input.isna().any()
        or not g.new_one.eq(
            idx.set_index(keys)
            .new_one.reindex(pd.MultiIndex.from_frame(g[keys]))
            .to_numpy()
        ).all()
    ):
        raise ValueError("Incomplete support panel")
    return g, {"available-inputs": idx, "one-predictions": extra, "plan-inputs": plans}


def training_panel(g, tests):
    def collect(name):
        return pd.concat(
            [load(HERE / "extension" / d / (name + ".csv")) for d in DISEASES],
            ignore_index=True,
        )

    tab = collect("training_support")
    obs = collect("observed")
    pending = collect("pending")
    gains = collect("gains")
    stages = ["previous", "lower", "matched"]
    names = ["ParticleGAN 22", "ParticleGAN 251"]
    use = tab[tab.comparison.isin(["expanded", "one level"])]
    counts = (
        use.assign(exact=use.same_families.gt(0), several=use.same_families.ge(3))
        .groupby("training")
        .agg({"key": "size", "exact": "sum", "several": "sum", "within": "sum"})
        .loc[stages]
    )
    pair = pending[pending.training.eq("matched")]
    pos = obs[obs.pass_direct].set_index("training").loc[stages]
    m = obs[obs.comparison.eq("lowest tested") & obs.training.eq("lower")]
    rank = gains[
        gains.comparison.eq("lowest tested")
        & gains.subset.eq("all")
        & gains.training.eq("lower")
        & gains.method.isin(names)
        & gains.reference_training.eq("previous")
        & gains.disease.eq("osteo")
    ]
    if (
        counts.values.tolist()
        != [[600, 393, 341, 489], [600, 466, 414, 562], [600, 578, 526, 600]]
        or len(obs) != 3 * (255 + 90 + 60)
        or pos.name.tolist() != ["pralatrexate"] * 3
        or not pos.nearby_warning.all()
        or pos[
            ["Rank Median", "Rank CellGemma only", *["Rank " + name for name in names]]
        ].values.tolist()
        != [[1, 20, 2, 2], [1, 11, 2, 2], [1, 5, 2, 2]]
        or m.groupby("disease").size().to_dict() != {"osteo": 56, "alz": 4}
        or m.pass_generated.any()
        or not rank.method.eq(rank.reference).all()
        or len(rank) != 2
        or rank.lo.ge(0).any()
        or rank.hi.le(0).any()
        or rank.ordering.any()
        or rank.gain.any()
        or len(pair) != 162
        or pair.previous_families.gt(0).sum() != 65
        or pair.previous_families.ge(3).sum() != 26
        or pair.previous_within.sum() != 99
    ):
        raise ValueError("Recheck restored amounts and outcome comparisons")
    for d in DISEASES:
        verdict = json.loads((HERE / "extension" / d / "decision.json").read_text())
        if verdict.pop("enough") != (d == "osteo") or any(verdict.values()):
            raise ValueError("Reconsider amount training")
    current = tab[tab.training.eq("matched")]
    selected = current[current.comparison.eq("unresolved")]
    columns = ["disease", "key", "name"]
    z = selected.pivot(index=columns, columns="side", values="same_families").rename(
        columns={"low": "families_low", "high": "families_high"}
    )
    p = pair[
        [
            *columns,
            "low",
            "high",
            "previous_families",
            "matched_families",
            "matched_within",
        ]
    ].join(z, on=columns, validate="1:1")
    if not p.matched_families.eq(
        p[["families_low", "families_high"]].min(axis=1)
    ).all():
        raise ValueError("Count families separately at each amount")
    x = tests.merge(p, on=[*columns, "low", "high"], validate="1:1")
    y = x[x.tests_both]
    strongest = y[y.matched_families.ge(3) & y.under_peak & ~y.warning]
    if (
        len(x) != 50
        or len(y) != 19
        or y.matched_families.ge(3).sum() != 5
        or strongest.name.tolist() != ["rabeprazole"]
        or strongest[["families_low", "families_high"]].values.tolist() != [[43, 86]]
    ):
        raise ValueError("Check shared tests at matched amounts")
    limits = current.groupby("disease").minimum.first()
    g = g.merge(
        p.rename(columns={"low": "training_low", "high": "training_high"}),
        on=columns,
        how="left",
        validate="1:1",
    )
    if not (
        g.low.fillna(g.extra_low).equals(g.training_low)
        and g.high.fillna(g.extra_high).equals(g.training_high)
        and g.matched_within.notna().equals(g.available_input.eq("two levels"))
    ):
        raise ValueError("Unmatched query")
    g["new_training_min"] = g.disease.map(limits)
    g["below_new_min"] = g.free_peak.lt(g.new_training_min).where(g.minimum.notna())
    g["new_range_for_two"] = g.free_peak.ge(2 * g.new_training_min).where(
        g.minimum.notna()
    )
    pl = current[current.comparison.eq("earlier test plan")]
    if (
        len(pl) != 64
        or pl.same_families.gt(0).sum() != 1
        or pl.groupby(columns).within.all().sum() != 6
        or g.loc[g.stage.eq("no level"), "new_range_for_two"].sum() != 201
    ):
        raise ValueError("Update planning ranges")
    chart = bars(
        [
            ("Original training data", int(counts.loc["previous", "exact"]), ""),
            ("Added lower amounts", int(counts.loc["lower", "exact"]), ""),
            (
                "Added all available matches",
                int(counts.loc["matched", "exact"]),
                "last",
            ),
            ("All amounts to check", len(use) // 3, ""),
        ]
    )
    return (
        g,
        chart,
        {
            "training-levels": tab,
            "training-results": obs,
            "training-gaps": pending,
            "training-scores": collect("scores"),
            "training-gains": gains,
            "training-by-amount": collect("by_amount"),
            "training-slots": collect("pending_counts"),
            "training-tests": x,
            "training-readings": collect("amounts"),
        },
    )


def head_records(data):
    # Tabular data remain available as plain CSV. Use compact indices for
    # the in-page comparison, retaining exact printed concentration strings.
    examples = {
        "copd": ["CHEMBL1542", "CHEMBL31"],
        "osteo": ["CHEMBL521686", "CHEMBL98"],
        "alz": ["CHEMBL521686", "CHEMBL98"],
    }
    models = {
        "ParticleGAN 22": "ParticleGAN · run 1",
        "ParticleGAN 251": "ParticleGAN · run 2",
        "CellGemma only": "CellGemma alone",
        "Full ridge": "Regression with all inputs",
        "Median": "Middle reading",
    }
    values = {}
    for d in DISEASES:
        pairs = data["pairs"]
        t = pairs[pairs.disease.eq(d) & pairs.rule.eq("highest")]
        ids = set(t.a) | set(t.b)
        m = data["observed"]
        u = m[m.disease.eq(d) & m.previous & m.key.isin(ids)]
        names = {
            r.key: [pretty(r.name), fmt(r.low), fmt(r.high)] for r in u.itertuples()
        }
        lines = sorted(set(t.lines))
        cells = {g: i for i, g in enumerate(lines)}
        p = data["predictions"]
        v = p[p.disease.eq(d) & p.rule.eq("highest")]
        cols = ["a", "b", "low", "high", "lines", "n", "earlier"]
        if (
            u.cutoff.nunique() != 1
            or set(names) != ids
            or len(u) != len(names)
            or not v[cols].equals(t[cols])
            or t.duplicated(["a", "b"]).any()
        ):
            raise ValueError("Mismatched pair records")
        result = {}
        for row, pred in zip(t.to_dict("records"), v.to_dict("records"), strict=True):

            def growth(k, row=row):
                return 2 if row["warning_" + k] else int(row["under_peak_" + k])

            def sign(x):
                return 1 if x > 0 else -1 if x < 0 else 0

            orders = [sign(pred[k]) for k in models]
            if any(
                0.5 + 0.5 * int(row["minimum_order"]) * order != row[k]
                for k, order in zip(models, orders, strict=True)
                if row["minimum_order"]
            ):
                raise ValueError("Discordant predictions")
            if any(float(fmt(row[s])) != row[s] for s in ("low", "high")):
                raise ValueError("Display amount would be rounded")
            result[row["a"] + "|" + row["b"]] = [
                fmt(row["low"]),
                fmt(row["high"]),
                cells[row["lines"]],
                int(row["earlier"]),
                int(row["minimum_order"]),
                f"{row['minimum_a']:.5g}",
                f"{row['minimum_b']:.5g}",
                int(row["pass_direct_a"]),
                int(row["pass_direct_b"]),
                int(row["stable"]),
                growth("a"),
                growth("b"),
                int(row["shared"]),
                *orders,
            ]
        if "|".join(sorted(examples[d])) not in result or len(result) != len(t):
            raise ValueError("Missing default comparison")
        values[d] = {
            "names": names,
            "lines": lines,
            "example": examples[d],
            "pairs": result,
            "methods": list(models.values()),
            "cutoff": fmt(u.cutoff.iloc[0]),
        }
    return json.dumps(
        values, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")


def more_checks():
    batches = load(HERE / "batches/results.csv")
    covered = load(HERE / "batches/counts.csv").set_index("disease").loc[DISEASES]
    removals = load(HERE / "thinning/results.csv")
    outside = load(HERE / "outside/results.csv")
    counts = load(HERE / "outside/counts.csv").set_index("disease").loc[DISEASES]
    direct = load(HERE / "outside/tests.csv")
    sample = (
        direct[
            direct.view.eq("direct") & direct.test.eq("split") & direct.panel.eq("all")
        ]
        .set_index("disease")
        .loc[DISEASES]
    )
    support = load(HERE / "expanded/support.csv")
    old = support.old_fixed_three.ge(30)
    new = support.fixed_three.ge(30)
    if (
        (len(support), old.sum(), new.sum(), (new & support.direct_open).sum())
        != (162, 21, 35, 20)
        or covered.questions.tolist() != [2503, 2633, 20]
        or covered.complete.tolist() != [2503, 2633, 9]
        or counts.families.tolist() != [231, 181, 45]
        or counts.drugs.tolist() != [250, 183, 46]
        or counts.comparisons.tolist() != [81066, 49957, 2068]
        or sample.amount_pairs.sum() != 4781
        or bool(direct.positive_pairs.sum())
        or len(load(HERE / "outside/signals.csv"))
    ):
        raise ValueError("Revisit repeat-response and coverage statements")
    for source in ["batches", "outside", "expanded/training", "expanded/transfer"]:
        decision = load(HERE / source / "decisions.csv")
        if not len(decision) or decision.prefer.any() or decision.credit.any():
            raise ValueError("Ranking conclusion changed")
    if load(HERE / "thinning/decisions.csv").larger_than_random.any():
        raise ValueError("Review batch attribution")
    subset = batches[
        batches.panel.eq("all")
        & batches.weight.eq("drugs")
        & batches.disease.eq("copd")
    ].set_index("method")
    draws = removals[
        removals.weight.eq("drugs") & removals.disease.eq("copd")
    ].set_index(["view", "method"])
    if not subset.index.is_unique or not draws.index.is_unique:
        raise ValueError("Repeated score")
    series = []
    for label, view in [
        ("All training data", "full"),
        ("Separate lab batches", "excluded"),
        ("Remove as many at random", "amount-average"),
        ("Keep amounts together", "together-average"),
    ]:
        parts = []
        for seed in [22, 251]:
            method = f"original ParticleGAN {seed}"
            r = draws.loc[(view, method)]
            if (
                view in ("full", "excluded")
                and abs(subset.loc[f"{view} {method}", "accuracy"] - r.accuracy) > 1e-10
            ):
                raise ValueError("Batch replay mismatch")
            if (
                r.comparisons != 2503
                or r.draws != 2000
                or not (0.35 < r.lo <= r.accuracy <= r.hi < 0.65)
            ):
                raise ValueError("Review interval scale or coverage")
            parts.append(r)
        series.append((label, parts))
    if [[round(r.accuracy * 100, 1) for r in g] for _, g in series] != [
        [54.1, 55.5],
        [49.6, 50.3],
        [50.2, 49.5],
        [52.4, 52.3],
    ]:
        raise ValueError("Check the lung comparison")
    plot = []
    for label, parts in series:
        plot.append(f'<div class="rep-group"><strong>{label}</strong>')
        for i, row in enumerate(parts, 1):
            low, mid, high = [
                (v - 0.35) / 0.30 * 100 for v in (row.lo, row.accuracy, row.hi)
            ]
            plot.append(
                f'<div class="rep-row r{i}"><span>Run {i}</span><div class="rep-axis" aria-hidden="true"><i style="left:{low:.3f}%;width:{high - low:.3f}%"></i><b style="left:{mid:.3f}%"></b></div>'
                f'<span class="sr">95% interval {row.lo:.1%} to {row.hi:.1%}. </span><strong>{row.accuracy:.1%}</strong></div>'
            )
        plot.append("</div>")
    other = outside[outside.weight.eq("design")].set_index(["disease", "method"])
    rows = []
    for d in DISEASES:
        records = [
            other.loc[(d, name)]
            for name in (
                "extended aligned ParticleGAN 22",
                "extended aligned ParticleGAN 251",
                "extended Mean",
                "extended Reference ridge",
            )
        ]
        if any(
            r.families != counts.loc[d, "families"]
            or r.comparisons != counts.loc[d, "comparisons"]
            or r.only_hits
            or not r.complete
            for r in records
        ):
            raise ValueError("Mismatched independent families")
        rows.append(
            f'<div><h3>{LABELS[d]}</h3><span class="small">{counts.loc[d, "drugs"]} compounds · {counts.loc[d, "families"]} families</span>'
            f"<dl><dt>ParticleGAN</dt><dd>{records[0].accuracy:.1%} / {records[1].accuracy:.1%}</dd>"
            f"<dt>Average</dt><dd>{records[2].accuracy:.1%}</dd>"
            f"<dt>Regression</dt><dd>{records[3].accuracy:.1%}</dd>"
            f"<dt>Lab order repeated</dt><dd>{counts.loc[d, 'agreement_design']:.1%}</dd></dl></div>"
        )
    return (
        "".join(plot),
        "".join(rows),
        {
            "other-compounds": outside,
            "other-families": counts.reset_index(),
            "batch-comparison": batches,
            "amount-controls": removals,
            "training-support": support,
        },
    )


def matching_panel():
    base = HERE / "matching"
    q = load(base / "primary.csv")
    delta = load(base / "changes.csv")
    calls = load(base / "decisions.csv")
    counts = load(base / "counts.csv")
    examples = load(base / "examples.csv")
    selected = calls[
        calls.rule.eq("highest") & calls.group.eq("all") & calls.weight.eq("drugs")
    ]
    inputs = examples[
        examples.panel.eq("examples")
        & examples.test.eq("split")
        & examples.view.eq("direct")
    ].set_index("disease")
    t = q.pivot(index="disease", columns="method", values="accuracy").loc[DISEASES]
    scores = [
        "fitted ParticleGAN 22",
        "fitted ParticleGAN 251",
        "Pair fit",
        "CellGemma only",
    ]
    if (
        len(selected) != 12
        or selected[["stage_gain", "credit", "prefer"]].any().any()
        or inputs.loc[DISEASES, "positive_drugs"].tolist() != [3, 2, 0]
        or not inputs.all_warnings.eq(inputs.positive_drugs).all()
        or (t[scores] * 100).round(1).values.tolist()
        != [[55, 56, 55.6, 55.9], [53.7, 52.9, 51, 53.5], [55, 40, 55, 65]]
    ):
        raise ValueError("Review conclusions about training data")
    hit = counts[counts.rule.eq("highest") & counts.group.eq("all")].set_index(
        "disease"
    )
    plots = []
    summary = []
    table = []
    for i, d in enumerate(DISEASES):
        block = load(base / d / "coverage.csv.gz")
        pairs = block[block.rule.eq("highest")]
        completion = load(base / d / "completion.csv")
        if (
            len(completion) != 8
            or not completion.status.eq("completed").all()
            or len(pairs) != hit.at[d, "pairs"]
        ):
            raise ValueError("Changed test scope")
        start, end = [int(pairs[c + "_three"].ge(30).sum()) for c in ("old", "full")]
        typical = [int(pairs[c + "_three"].median()) for c in ("old", "full")]
        if [start, end, len(pairs), *typical] != [
            [695, 1979, 2503, 4, 101],
            [357, 886, 2633, 6, 18],
            [20, 20, 20, 52, 52],
        ][i]:
            raise ValueError("Training coverage changed")
        x = load(base / d / "training.csv.gz")
        n = int(x.prior_n.gt(0).sum())
        summary.append(
            {
                "disease": d,
                "test_pairs": len(pairs),
                "previous_amounts": n,
                "complete_amounts": len(x),
                "previous_typical": typical[0],
                "complete_typical": typical[1],
                "earlier_above_minimum": start,
                "now_above_minimum": end,
                "training_positives": inputs.at[d, "positive_drugs"],
                "growth_warnings": inputs.at[d, "all_warnings"],
            }
        )
        bars = []
        for tag, num in (("Before", start), ("Now", end)):
            mark = "last" if tag == "Now" else ""
            bars.append(
                f'<div class="reach"><span>{tag}</span><div class="track" aria-hidden="true"><i class="{mark}" style="width:{num / len(pairs) * 100:.4f}%"></i></div><b>{num:,}</b></div>'
            )
        plots.append(
            f'<div class="statline"><strong>{LABELS[d]}</strong><span>out of {len(pairs):,}</span></div>'
            + "".join(bars)
        )
        table.append(
            f"<table><caption>{LABELS[d]}</caption><tbody>"
            f'<tr><th scope="row">ParticleGAN</th><td>{t.at[d, scores[0]]:.1%} / {t.at[d, scores[1]]:.1%}</td></tr>'
            f'<tr><th scope="row">Simple rule</th><td>{t.at[d, scores[2]]:.1%}</td></tr>'
            f'<tr><th scope="row">CellGemma alone</th><td>{t.at[d, scores[3]]:.1%}</td></tr></tbody></table>'
        )
    if sum(r["complete_amounts"] - r["previous_amounts"] for r in summary) != 1509:
        raise ValueError("Restoration count")
    return (
        "\n".join(plots),
        "\n".join(table),
        {
            "training-matches": pd.DataFrame(summary),
            "matched-accuracy": q,
            "matched-changes": delta,
            "training-signals": examples,
        },
    )


def proposal_panel():
    f = HERE / "proposals"
    decisions = load(f / "decision.csv")
    attempts = load(f / "completion.csv")
    sets = load(f / "diversity.csv")
    measures = load(f / "scores.csv")
    exact = measures[
        measures.primary & measures.scope.eq("complete") & measures.test.eq("head")
    ]
    table = exact.pivot(index="study", columns="method", values="accuracy").loc[
        DISEASES
    ]
    arms = ["v21-linear 22", "v21-linear 251", "Full ridge"]
    counts = sets[sets.panel.eq("family")].set_index("arm")
    if (
        decisions.ordering.any()
        or decisions.generator.any()
        or len(attempts) != 180
        or attempts[attempts.status.ne("completed")].arm.value_counts().to_dict()
        != {"v17-linear": 5}
        or not counts.loc[["v17-tanh", "v21-linear"], "finished"].eq(30).all()
        or counts.loc[["v17-tanh", "v21-linear"], "drug_lists"].round(2).tolist()
        != [1.17, 20.17]
        or (table[arms] * 100).round(1).values.tolist()
        != [[50.9, 47.4, 53.3], [53.7, 54.8, 55.9], [40, 35, 60]]
    ):
        raise ValueError("Review the ParticleGAN conclusion")
    bars = []
    for arm, label in [
        ("v17-tanh", "Earlier recipe"),
        ("v21-linear", "New recipe"),
        ("Untrained", "Before any training"),
    ]:
        n = counts.at[arm, "drug_lists"]
        mark = "last" if arm == "v21-linear" else ""
        bars.append(
            f'<div class="statline"><span>{label}</span><b>{n:.1f}</b></div><div aria-hidden="true" class="track"><i class="{mark}" style="width:{n / 24 * 100:.4f}%"></i></div>'
        )
    cells = []
    for k, row in table.iterrows():
        rates = "".join(f"<td>{row[name]:.1%}</td>" for name in arms)
        cells.append(f'<tr><th scope="row">{LABELS[k]}</th>{rates}</tr>')
    return (
        "\n".join(bars),
        "\n".join(cells),
        {"proposal-accuracy": exact, "proposal-search": sets},
    )


def head_panel():
    data = {
        k: pd.concat(
            [
                load(HERE / "head_to_head" / d / f"{k}.csv").assign(disease=d)
                for d in DISEASES
            ],
            ignore_index=True,
        )
        for k in (
            "scores",
            "gains",
            "predictions",
            "observed",
            "pairs",
            "decision",
            "design",
        )
    }
    z = data["decision"]
    a = z[z.primary].set_index("disease").loc[DISEASES]
    p = data["pairs"]
    t = p[p.rule.eq("highest")]
    new = t[~t.earlier]
    if (
        a.pairs.tolist() != [2503, 2633, 20]
        or a.drugs.tolist() != [111, 121, 7]
        or a.families.tolist() != [101, 112, 6]
        or len(new) != 3886
        or t.earlier.sum() != 1270
        or len(data["observed"]) != 2520
    ):
        raise ValueError("Check matching")
    obs = data["observed"]
    hit = obs[obs.pass_direct]
    if (
        len(hit) != 3
        or set(hit.name) != {"pralatrexate"}
        or set(hit.disease) != {"osteo"}
        or not hit.warning.all()
        or not obs.pass_direct.equals(obs.pass_generated)
        or obs.key.nunique() != 160
        or len(set(t.a) | set(t.b)) != 159
        or int(t.stable.sum()) != 3061
        or int(t.sole_hit.sum()) != 27
        or t.both_clear.sum() != 319
        or t.shared.sum() != 692
        or z.ordering.any()
        or z.credit_cellgemma.any()
    ):
        raise ValueError("Check head-to-head conclusion")
    scores = data["scores"]
    part = scores[
        scores.rule.eq("highest") & scores.group.eq("all") & scores.weight.eq("drugs")
    ]
    methods = ["ParticleGAN 22", "ParticleGAN 251", "CellGemma only", "Full ridge"]
    if part.pivot(index="disease", columns="method", values="correct").loc[
        DISEASES, methods
    ].values.tolist() != [
        [1237, 1318, 1405, 1333],
        [1423, 1416, 1418, 1472],
        [11, 7, 12, 12],
    ]:
        raise ValueError("Verify percentages")
    chart = bars(
        [
            ("One choice per medicine", int(t.earlier.sum()), ""),
            ("A match for each pair", len(t), "last"),
        ]
    )
    return chart, head_records(data), {"head-" + k: v for k, v in data.items()}


def family_scores():
    files = {
        k: pd.concat(
            [
                load(HERE / "families" / d / f"{k}.csv").assign(disease=d)
                for d in DISEASES
            ],
            ignore_index=True,
        )
        for k in (
            "scores",
            "gains",
            "panels",
            "observed",
            "pairs",
            "decision",
            "cutoffs",
            "folds",
        )
    }
    decisions = files["decision"]
    key = decisions[decisions.primary]
    if (
        len(key) != 1
        or key.disease.item() != "copd"
        or decisions.ordering.any()
        or decisions.credit_cellgemma.any()
        or key[
            [
                "questions",
                "panels",
                "compounds",
                "families",
                "distinct_compound_comparisons",
                "comparisons",
                "compounds_passing",
            ]
        ].values.tolist()
        != [[13, 8, 116, 115, 1203, 6748, 0]]
    ):
        raise ValueError("Held family conclusion changed")
    x = files["scores"]
    t = x[
        x.direct_open
        & x.disease.eq("copd")
        & x.group.eq("exact")
        & x.weight.eq("question")
    ].set_index("method")
    if t.loc[
        ["Direct ridge", "ParticleGAN 22", "ParticleGAN 251", "CellGemma only"],
        "accuracy",
    ].mul(100).round(1).tolist() != [57.9, 55.4, 57.1, 54.6]:
        raise ValueError("Check ordering figures")
    m = files["observed"]
    if len(m) != 1323 or set(m[m.hit].name) != {"sapanisertib"} or m.hit.sum() != 2:
        raise ValueError("Check single positive")
    return {"family-" + k: v for k, v in files.items()}


def family_panel(g):
    def rows(stem):
        return pd.concat(
            [
                load(HERE / "families" / d / f"{stem}.csv").assign(disease=d)
                for d in DISEASES
            ],
            ignore_index=True,
        )

    q = rows("questions")
    members = rows("members")
    exact = q[q.group.eq("exact")]
    primary = exact[exact.direct_open]
    near = q[q.group.eq("nearby")]
    one = primary[primary.under_peak & ~primary.warning]
    checks = [
        ("previous_both", 18),
        ("previous_fixed", 12),
        ("three_lines", 77),
        ("three_shared", 29),
        ("fixed_three", 21),
    ]
    if (
        len(q) != 162
        or q.direct_open.sum() != 114
        or len(q[q.n.lt(3)]) != 23
        or any(q[k].ge(30).sum() != v for k, v in checks)
        or exact.groupby("disease").size().to_dict() != {"copd": 15, "osteo": 6}
        or len(primary) != 13
        or not primary.disease.eq("copd").all()
        or one.name.tolist() != ["papaverine"]
        or one[["previous_fixed", "fixed_three"]].values.tolist() != [[2, 98]]
        or q[q.name.eq("rabeprazole")][
            ["both", "three_lines", "three_shared", "fixed_three"]
        ].values.tolist()
        != [[35, 24, 9, 6]]
        or not q.fixed_three.ge(30).equals(q.group.eq("exact"))
        or not q.nearby_families.ge(30).equals(q.group.eq("nearby"))
        or len(near) != 14
        or not near.disease.eq("alz").all()
        or not near.direct_open.all()
        or not near.low.eq(0.37037).all()
        or not near.high.eq(1.11111).all()
        or not near.tested_low.eq(0.37).all()
        or not near.tested_high.eq(1.11).all()
        or members.duplicated(["disease", "panel", "family"]).any()
        or members.panel.nunique() != 21
        or len(members) != 1323
        or not q.loc[q.panel.notna(), "panel"]
        .map(members.groupby("panel").size())
        .eq(q.families.dropna())
        .all()
    ):
        raise ValueError("Recheck matches on two amounts in the same three cells")
    keys = [
        "disease",
        "key",
        "name",
        "family",
        "training_low",
        "training_high",
        "matched_families",
    ]
    cols = [
        "n",
        "direct_open",
        "previous_both",
        "previous_fixed",
        "both",
        "three_lines",
        "three_shared",
        "fixed_three",
        "nearby_families",
        "tested_low",
        "tested_high",
        "cells",
    ]
    info = q.rename(columns={"low": "training_low", "high": "training_high"})[
        keys + cols
    ]
    g = g.merge(
        info.rename(columns={k: "panel_" + k for k in cols}),
        on=keys,
        how="left",
        validate="1:1",
    )
    if not g.panel_fixed_three.notna().equals(g.available_input.eq("two levels")):
        raise ValueError("Incomplete query join")
    return g, {"family-matches": q, "family-members": members}


def panel_note(r, tags):
    if r.panel_three_lines >= 30:
        tags.append("samedoses")
    if r.panel_three_shared >= 30:
        tags.append("sharedlines")
    if r.panel_fixed_three >= 30:
        tags.append("samecells")
        if r.panel_direct_open:
            tags.append("openmatch")
    if r.panel_nearby_families >= 30:
        tags.append("nearbycells")
    if r.panel_n < 3:
        return " This drug has fewer than three other cell lines with both amounts."
    n = int(r.panel_fixed_three)
    word = "family" if n == 1 else "families"
    text = f" In the wider archive, {n} other drug {word} had both exact amounts in the same three cell lines."
    if r.panel_nearby_families >= 30:
        text += f" At nearby amounts ({fmt(r.panel_tested_low)} and {fmt(r.panel_tested_high)} µM), {int(r.panel_nearby_families)} families match."
    if r.panel_fixed_three >= 30 or r.panel_nearby_families >= 30:
        text += " The three lines were " + r.panel_cells.replace("|", ", ") + "."
    return text


def input_note(r, tags):
    if r.available_input == "identity or exposure":
        return ""
    if r.stage == "no level" and r.below_training:
        tags.append("below")
    if r.available_input == "two levels":
        tags.append("tworef")
        if r.matched_within:
            tags.append("inrange")
        if r.matched_families >= 1:
            tags.append("bothtrained")
        if r.matched_families >= 3:
            tags.append("several")
        note = "Other cells have enough repeat readings for a two-amount prediction."
        note += f" After adding data, the models trained on {int(r.families_low)} drug {'family' if r.families_low == 1 else 'families'} at the lower amount and {int(r.families_high)} at the higher amount."
        if not r.matched_within:
            note += " At least one amount is still outside the training range."
        note += panel_note(r, tags)
    elif r.available_input == "one level":
        tags.append("oneref")
        note = f"Other cells give us a prediction at {fmt(r.at_one_uM)} µM using {plural(r.references_at_one, 'cell line')}."
        if r.levels > 1:
            note += " Two amounts were too close together for a pair."
        if r.new_one:
            tags.append("newone")
            if r.target_plates == 1:
                tags.append("once")
                note += (
                    " The only reading in the target cells at this amount fell short."
                )
            else:
                tags.append("nonehere")
                note += " We have no reading in the target cells at this amount."
        else:
            note += " This amount was in the 90 repeat checks."
        if not r.one_in_range:
            note += " This is outside the original model’s training range."
    elif r.available_input == "no matching line":
        tags.append("noref")
        note = "No other cell line had repeat readings within the earlier estimate."
        if r.any_plates > 0:
            note += " Allowing a single reading would still leave us short of a pair."
    else:
        raise ValueError("Unknown support group")
    if r.stage == "no level" and r.below_training:
        note += f" The estimated free peak was below the lowest amount used to train the original model ({fmt(r.train_min)} µM)."
        if r.below_new_min:
            tags.append("stillbelow")
            note += (
                f" It is still below the new minimum of {fmt(r.new_training_min)} µM."
            )
        else:
            note += " It now falls inside the training range."
    if pd.notna(r.plan_low):
        if pd.notna(r.near_n):
            if r.plan_shared_lines:
                tags.append("exactplan")
                note += f" {int(r.near_n)} other cell lines have repeats at both planned amounts. Neither amount has a reading in the target cells."
            else:
                tags.append("nearplan")
                note += f" {int(r.near_n)} lines have repeats at {fmt(r.near_low)} and {fmt(r.near_high)} µM. At least one differs from the plan."
        elif r.available_input == "two levels":
            note += " The two amounts differ from the planned pair."
        if not r.plan_in_range:
            note += " The original training data do not span both planned amounts."
    return note


def display(check):
    export_budget(check)
    g = load(HERE / "gaps.csv")
    stage, first_files = plate_panel()
    g = g.merge(stage, on=["disease", "key"], how="left", validate="1:1")
    if g.stage.isna().any():
        raise ValueError("No measurement status")
    sides, tests, matched = response_panel()
    g = g.merge(
        sides[
            [
                "disease",
                "key",
                "name",
                "low",
                "high",
                "original_first",
                "response_first",
                "original_picks",
                "response_picks",
                "tests_both",
                "either_first",
                "pg_shift",
                "same_direction",
                "two_growth",
            ]
        ],
        on=["disease", "key", "name", "low", "high"],
        how="left",
        validate="1:1",
    )
    if g.either_first.notna().sum() != 138:
        raise ValueError("Drug or level mismatch")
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
    gaincounts, gain, retention, extra_files = coverage_panel(decisions)
    add = extra_files["additional-gaps"]
    fields = [
        "disease",
        "key",
        "name",
        "n",
        "low",
        "high",
        "direct_open",
        "all_miss",
        "under_peak",
        "warning",
        "Rank ParticleGAN 22",
        "Rank ParticleGAN 251",
    ]
    extra = (
        add[fields]
        .copy()
        .rename(columns={"Rank ParticleGAN 22": "run1", "Rank ParticleGAN 251": "run2"})
    )
    extra["pool"] = extra.disease.map(
        extra_files["expanded-ranks"].groupby("disease").size()
    )
    extra = extra.rename(
        columns={
            k: "extra_" + k
            for k in extra.columns
            if k not in ["disease", "key", "name"]
        }
    )
    g = g.merge(extra, on=["disease", "key", "name"], how="left", validate="1:1")
    if g.extra_n.notna().sum() != 24 or g[g.extra_n.notna()].references.notna().any():
        raise ValueError("New comparisons overlap original")
    g, support_files = support_panel(g)
    g, train_graph, train_files = training_panel(g, tests)
    g, family_files = family_panel(g)
    more_plot, more_rows, more_files = more_checks()
    matched_plot, matched_rows, matched_files = matching_panel()
    new_bars, new_rows, proposal_files = proposal_panel()
    graph, comparisons, head_files = head_panel()
    records = [status(r) for r in g.itertuples()]
    records.sort(
        key=lambda v: (
            "both" not in v["tags"],
            "flagged" in v["tags"],
            "growthboth" not in v["tags"],
            "stable" not in v["tags"],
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
        onelevel=80,
        single=57,
        absent=415,
        tworef=162,
        bothtrained=119,
        inrange=139,
        several=56,
        stillbelow=182,
        samedoses=77,
        sharedlines=29,
        samecells=21,
        openmatch=13,
        nearbycells=14,
        oneref=96,
        newone=59,
        once=20,
        nonehere=39,
        noref=294,
        below=314,
        exactplan=1,
        nearplan=3,
        both=19,
        stable=5,
        combined=50,
        new=40,
        shift=27,
        growthboth=2,
        flagged=4,
        extension=24,
        untested=11,
        excluded=13,
        withgrowth=6,
    ):
        raise ValueError(str(tags))
    page = (HERE / "report.html").read_text()
    cells = ""
    for d in [*DISEASES, None]:
        z = tests if d is None else tests[tests.disease.eq(d)]
        budget = [
            int(z.original_first.sum()),
            int(z.response_first.sum()),
            int(z.tests_both.sum()),
            len(z),
        ]
        if (
            budget
            != {
                "copd": [7, 8, 4, 11],
                "osteo": [7, 4, 4, 7],
                "alz": [15, 28, 11, 32],
                None: [29, 40, 19, 50],
            }[d]
            or not z.new.eq(4).all()
        ):
            raise ValueError("Revisit original and revised test counts")
        cells += (
            ("</tbody><tfoot>" if d is None else "")
            + '<tr><th scope="row">'
            + ("Total" if d is None else LABELS[d])
            + "</th>"
            + "".join(f"<td>{v}</td>" for v in budget)
            + "</tr>"
            + ("</tfoot>" if d is None else "")
        )
    table = (
        '<table aria-label="Missing tests that can change the difference in repeat signals"><thead><tr><th scope="col">Disease</th><th scope="col">First list</th><th scope="col">New list</th><th scope="col">On both</th><th scope="col">Distinct</th></tr></thead><tbody>'
        + cells
        + "</table>"
    )
    summaries = bars(
        [
            (
                "Testing the two lists separately",
                int(tests.original_first.sum() + tests.response_first.sum()),
                "",
            ),
            ("Counting shared tests once", len(tests), "last"),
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
            'These <a href="#find?show=absent">415 comparisons</a> lack readings in range. Start with one amount.',
        )
        + detail(
            "80",
            "One repeated level",
            'We can test a prediction at <a href="#find?show=onelevel">one amount</a>. All 80 need more data to check two amounts.',
        )
        + detail(
            "57",
            "Single readings",
            'We can check a <a href="#find?show=single">first reading</a>. A repeat would tell us whether it holds up.',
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
        "PAIRGRAPH": graph,
        "BATCHPLOT": more_plot,
        "OUTSIDEROWS": more_rows,
        "MATCHPLOT": matched_plot,
        "MATCHROWS": matched_rows,
        "PROPOSALROWS": new_rows,
        "PROPOSALBARS": new_bars,
        "PAIRRECORDS": comparisons,
        "TRAINING": train_graph,
        "FAMILY": bars(
            [
                (
                    '<a href="#find?show=samedoses">Both amounts, any three lines</a>',
                    tags["samedoses"],
                    "",
                ),
                (
                    '<a href="#find?show=sharedlines">Three lines in common with the drug</a>',
                    tags["sharedlines"],
                    "",
                ),
                (
                    '<a href="#find?show=samecells">Same three lines for every drug</a>',
                    tags["samecells"],
                    "last",
                ),
            ]
        ),
        "GAINCOUNTS": gaincounts,
        "GAIN": gain,
        "HIDDEN": retention,
        "SUPPORT": bars(
            [
                ('<a href="#find?show=tworef">Two amounts</a>', tags["tworef"], "last"),
                (
                    '<a href="#find?show=oneref">One usable amount</a>',
                    tags["oneref"],
                    "last",
                ),
                (
                    '<a href="#find?show=noref">No repeat in other cells</a>',
                    tags["noref"],
                    "",
                ),
                (
                    '<a href="#find?show=blood">Check blood level or drug form</a>',
                    tags["blood"],
                    "",
                ),
            ]
        ),
        "BARS": summaries,
        "REPLAY": history,
        "SAME": matched,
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
        "SCRIPT": (HERE / "search.js").read_text()
        + "\n"
        + (HERE / "compare.js").read_text(),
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
        **extra_files,
        **first_files,
        **support_files,
        **train_files,
        **family_files,
        **head_files,
        **matched_files,
        **more_files,
        **proposal_files,
        **family_scores(),
        **matched_panel(),
        "comparisons": g,
        "shared-tests": tests[tests.tests_both],
        "all-tests": tests,
        "joined-ranks": sides,
        "matched-order": load(HERE / "same_amounts.csv"),
        "matched-pairs": load(HERE / "comparisons_at_same_levels.csv"),
        "model-limits": load(HERE / "margins.csv"),
        "needed-results": load(HERE / "constraints.csv"),
        "list-ranges": load(HERE / "shortlist_bounds.csv"),
        "response-scores": concatenate("response/evaluation"),
        "response-intervals": concatenate("response/intervals"),
        "response-shifts": concatenate("response/shifts"),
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
