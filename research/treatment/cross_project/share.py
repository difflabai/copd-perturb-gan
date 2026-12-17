"""Build the standalone lookup from the pinned cross-project tables."""

import csv
from collections import Counter, defaultdict
from html import escape as e
from pathlib import Path

from collect import LABELS, PROJECTS
from models import results

HERE = Path(__file__).resolve().parent
HEADINGS = {
    "Fell short": ("miss", "Fell short"),
    "Too little data": ("gap", "Too little data"),
    "Depends on the study": ("mixed", "Studies disagree"),
}
LABEL_GAP = {
    "lower": "Tests too high",
    "single": "One reading",
    "blood": "No blood level",
    "close": "Too close together",
    "uncertain": "Blood range unclear",
    "material": "Drug identity unclear",
}
HEAD = {
    "copd": "Blood studies let us check three more drugs in specific groups. All three missed the gene target.",
    "osteo": "Studies disagree for azacitidine. Two other tests found much less cell growth at the same level. We’d set it aside.",
    "alz": "More blood studies couldn’t supply the missing second test for metformin. Only one of five plates showed the signal.",
}
OUTCOMES = {
    "copd": ("Air blown out in one second", "mL", 0, "New trouble climbing stairs"),
    "osteo": ("Hip bone density", "g/cm²", 3, "Fracture record in year two"),
    "alz": ("Recall out of ten words", "words", 2, "New memory or decision problems"),
}


def read(n):
    with (HERE / (n + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def site(code):
    return "https://difflabai.github.io/" + PROJECTS[code][0] + "/"


def summary(code, records):
    name = LABELS[code]
    sizes = Counter(r["result"] for r in records if r["disease"] == name)
    n = sum(sizes.values())
    miss = sizes["Fell short"]
    gap = sizes["Too little data"]
    mixed = sizes["Depends on the study"]
    assert gap + mixed + miss == n
    note = '<span class="mixed"><b>1</b> mixed</span>' if mixed else ""
    marker = "<b></b>" if mixed else ""
    return f"""<article class="summary">
    <h3><a href="{site(code)}">{name}</a><span>{n} medicines</span></h3>
    <div class="meter" aria-hidden="true"><i style="width:{miss * 100 / n:.3f}%"></i>{marker}</div>
    <div class="counts"><span><b>{miss}</b> fell short</span>{note}<span><b>{gap}</b> incomplete</span></div>
    <p>{HEAD[code]}</p><p><a href="#find" data-quick="fits" data-code="{code}">{ {"copd": 11, "osteo": 5, "alz": 16}[code] } plans for missing tests</a></p></article>"""


def flaglist(r):
    tags = {HEADINGS[r["result"]][0]} | set(r["updated"]["filters"].split())
    gap = r["result"] == "Too little data"
    if gap:
        tags.add("g-" + r["gap"])
        for k in (
            "particle_pick",
            "two_levels",
            "human",
            "trial_link",
            "survey",
            "cell_test",
            "fixed_miss",
            "conditional",
            "growth_for_follow_up",
        ):
            if r[k] == "1":
                tags.add(k)
        if {"human", "two_levels"} <= tags:
            tags.add("overlap")
        if {"particle_pick", "two_levels"} <= tags:
            tags.add("pp")
        if r["human"] == "0" and r["cell_test"] == "0":
            tags.add("alone")
    if r.get("extra_lab"):
        tags.add("extra_lab")
        if gap:
            tags.add("extra_gap")
    if r["blood_update"] == "1":
        tags.add("new")
    return " ".join(sorted(tags))


def human_text(r, code, who, coverage):
    bits = []
    if r["trial_link"] == "1":
        ids = set((r["prior_ids"] + "|" + r["additional_ids"]).split("|")) - {""}
        assert ids and all(i.startswith("NCT") for i in ids)
        note = e(r["evidence_note"])
        b = "Related trial data may cover a different condition or population."
        if code == "copd" and r["name"] == "warfarin":
            b = "A safety concern in a different lung disease led us to set this aside."
        bits.append(
            f'<p>{b} <a href="{site(code)}trials.html#{e(r["key"].lower())}">Trial review for {who}</a></p>'
        )
        if note:
            bits.append(
                f'<p>{note} <a href="{e(r["evidence_url"])}">Earlier evidence for {who}</a></p>'
            )
    elif r["evidence_note"]:
        bits.append(
            f'<p>{e(r["evidence_note"])} <a href="{e(r["evidence_url"])}">Earlier evidence for {who}</a></p>'
        )
    for group, field in [("exams", "exam_with"), ("follow", "tracked_with")]:
        if not r[field]:
            continue
        exam = group == "exams"
        label, unit, dec, tracking = OUTCOMES[code]
        if not exam:
            label, unit, dec = tracking, "percentage points", 2
        lines = []
        for peer in r[field].split("|"):
            row = coverage[group, r["disease"], r["name"], peer]
            sign = 1 if row["first"] == r["name"] else -1
            n, m = sorted([sign * float(row["low"]), sign * float(row["high"])])
            diff = sign * float(row["difference"])

            def number(v, d=dec):
                return (f"{v:+.{d}f}" if round(v, d) != 0 else f"{0:.{d}f}").replace(
                    "-", "−"
                )

            lines.append(
                f"Compared with {e(peer)}, {number(diff)} {unit} (95% interval {number(n)} to {number(m)})."
            )
        lab = "Exam" if exam else "Follow-up"
        bits.append(
            f'<p><b>{label}.</b> {" ".join(lines)} <a href="{site(code)}{group}.html">{lab} for {who}</a></p>'
        )
    if r["survey"] == "1":
        bits.append(
            "<p>Adjusted group differences in separate surveys. The intervals are for each comparison alone. No follow-up met every check.</p>"
        )
    return bits


def context(r, code):
    row = r["updated"]
    tags = set(row["filters"].split())
    src = site(code)
    text = []
    more = []

    def jump(anchor, title):
        return f'<a href="{src}#{anchor}">{title}</a>'

    if "deciding" in tags:
        details = []
        if "swap_gap" in tags:
            details.append("generated versus measured cells")
        if "search_gap" in tags:
            details.append("ParticleGAN with and without the extra lab")
        if "regression_gap" in tags:
            details.append("the simple model with and without the extra lab")
        text.append(
            f'<p><b>Could change the comparison.</b> This result matters for {" and ".join(details)}. <a href="#differences">Why it matters</a></p>'
        )
    if "new_bone" in tags:
        verdict = "Missed the gene target."
        if "bone_fit" in tags:
            verdict = (
                "Met the gene target within the blood estimate. Missed at lower levels."
            )
        elif "bone_match" in tags:
            verdict = (
                "Met the gene target. No blood estimate."
                if row["bone_level_check"] == "Unknown"
                else "Met the gene target above the blood estimate."
            )
        text.append(
            f"<p><b>Recovered test.</b> {verdict} {jump('second-lab', 'See the second lab')}</p>"
        )
    if "extra_counts" in tags:
        text.append(
            f"<p><b>Recovered cell counts.</b> The first gene tests at the paired levels fell short. {jump('image-counts', 'Check the images')}</p>"
        )
    if "first_hit" in tags or "repeat_hit" in tags:
        detail = (
            "Matched in both checks."
            if "confirmed_hit" in tags
            else "Matched only on the repeat check."
            if "repeat_hit" in tags
            else "Matched on the first check. No repeat result."
            if row["repeat_match"] == ""
            else "Matched on the first check only."
        )
        more.append(
            f"<p><b>Gene target at the high level.</b> {detail} {jump('borrow-cells', 'Compare predictions')}</p>"
        )
    if "three_patterns" in tags:
        more.append(
            f"<p><b>Compared across diseases.</b> This pattern stood out on the repeat test. {jump('three-patterns', 'Why the level matters')}</p>"
        )
    if "extra_input" in tags:
        more.append(
            f"<p><b>Rank among this study’s drugs.</b> The simple model put it at {int(row['rank_without'])} without the extra lab and {int(row['rank_with'])} with it. {jump('borrow-cells', 'Check the model')}</p>"
        )
    if "form" in tags:
        text.append(
            f"<p><b>Form uncertain.</b> We set this earlier miss aside in a stricter check. The measured product, {e(row['qualify'])}, also fell short. {jump('active-forms', 'Check the form')}</p>"
        )
    if "groups" in tags:
        if "fresh" in tags or int(row["with_two"]):
            detail = f"{row['with_two']} of {row['peak_groups']} estimates covered both levels. The gene change fell short."
            if "fresh" not in tags:
                detail += " An earlier study also allowed this comparison."
            elif "stress" in tags:
                detail += " A comparison still fit under our stricter check."
            else:
                detail += " The stricter comparison lacked enough evidence."
        elif row["name"] == "metformin":
            detail = "35 of 59 estimates covered the same single test. Only one of five plates showed the gene change."
        else:
            detail = (
                "No group covered both levels across the full range of assumptions."
            )
        text.append(
            f"<p><b>Study check.</b> {detail} {jump('study-peaks', 'See the limits')}</p>"
        )
    if "fits" in tags:
        grade = {
            "strict": "Two labs have growth data at similar levels.",
            "all": "Two labs had growth results, but some records were incomplete.",
            "one lab": "One lab has growth data.",
        }[row["support"]]
        text.append(
            f'<p class="tip"><strong>Two gene tests needed.</strong> {grade} {jump("blood-fit", "Check the evidence")}</p>'
        )
        detail = (
            "We moved the proposed pair lower. " if row["plan"] == "change pair" else ""
        )
        more.append(
            f"<p>{detail}The proposed lab levels are {float(row['low']):.5g} and {float(row['high']):.5g} µM. These are cell tests only.</p>"
        )
        if "nearby" in tags:
            more.append(
                f"<p>We found time series near both proposed levels. Neither showed a late warning there. {jump('later-check', 'See the timing check')}</p>"
            )
        if row["name"] == "cimetidine":
            more.append(
                f"<p>One sample near a proposed level raised a warning. Another didn’t. {jump('later-check', 'Review the readings')}</p>"
            )
        if "separate" in tags:
            more.append(
                f"<p>Of 528 comparisons between model lists, {row['comparisons']} differ on this drug. A result would reduce uncertainty. Other differences would remain.</p>"
            )
        if row["name"] == "nilotinib" and code == "alz":
            text.append(
                f"<p>Spinal fluid levels covered both proposed tests at two visits. A memory benefit remains unproven. {jump('exposure', 'See the measurements')}</p>"
            )
    elif "put_aside" in tags:
        cause = {
            "unresolved": "We couldn’t verify enough free drug in blood.",
            "no alternative": "We couldn’t confirm a usable pair after the blood check.",
            "earlier studies disagree": "The earlier measurements disagree.",
        }[row["plan"]]
        text.append(
            f"<p><strong>Earlier plan on hold.</strong> {cause} {jump('blood-fit', 'See the review')}</p>"
        )
    elif "growth_for_follow_up" in flaglist(r).split() and not row["plan"]:
        more.append(
            "<p>An earlier growth screen had two readings. They haven’t qualified for the current plan.</p>"
        )
    if "late" in tags:
        text.append(
            f"<p><b>Delayed warning.</b> A separate cell test raised concerns at two levels. {jump('later-check', 'See when')}</p>"
        )
    if r["result"] == "Too little data":
        if "miss_any" in tags:
            more.append(
                "<p>Changing the blood estimate alone cannot give a pass. Every pair of existing gene tests missed at least one check.</p>"
            )
        if "two_readouts" in tags:
            more.append(
                f"<p>A separate cell test had two readings to compare. No promising result held up after the extra checks. {jump('second-reading', 'What the test measured')}</p>"
            )
        tip = {
            "verify": "Check the drug or blood estimate first.",
            "need_two": "We need two new concentrations.",
            "need_one": "We need a second concentration.",
            "repeat_only": "The individual samples cover two levels. At least one needs a repeat.",
        }
        [need] = [v for f, v in tip.items() if f in tags]
        if row["minimum"]:
            n = int(row["minimum"])
            need += f" We need at least {n} more plate reading{'s' if n != 1 else ''} for two plates at each level."
        more.append(
            f"<p><b>Repeat check.</b> {need} {jump('repeat-cost', 'How we counted')}</p>"
        )
    for field, label in [
        ("drug_studies", "Related trials"),
        ("additional_detail", "Narrower results"),
    ]:
        if not row[field]:
            continue
        trials = row[field].split("|")
        assert all(x[0:3] == "NCT" and x[3:].isdigit() and len(x) == 11 for x in trials)
        links = " · ".join(
            f'<a href="https://clinicaltrials.gov/study/{x}?tab=results">{x}</a>'
            for x in trials
        )
        more.append(
            f"<p><b>{label}.</b> The condition or measure may differ. {links}</p>"
        )
    return text, more


def card(r, code, coverage):
    name = LABELS[code]
    if r is None:
        return '<td class="absent"><span>Outside this search</span></td>'
    cls, verdict = HEADINGS[r["result"]]
    who = e(r["name"].capitalize()) + " · " + name
    text = [
        f'<td class="{cls}" data-tags="{flaglist(r)}" data-study="{code}"><span class="phone">{name}</span><span class="verdict">{verdict}</span>'
    ]
    reason = r["reason"].replace(" Growth data cover two lower levels.", "")
    if cls == "mixed":
        reason = "One short blood peak put both readings in range. Two other tests found much less growth at the same level."
    text.append(f"<p>{e(reason)}</p>")
    if r["source_check"]:
        note = {
            "pair across studies": "The two readings still fit under every other blood estimate we checked.",
            "no pair in checked studies": "The other blood studies did not support levels high enough for this comparison.",
            "depends on study or binding": "Whether both readings fit depends on the study or on how much drug was free in blood.",
        }[r["source_check"]]
        text.append(f"<p><b>Blood check.</b> {note}</p>")
    for a in r.get("extra_lab", []):
        unit = float(a["level"])
        passed = int(a["above"])
        total = int(a["units"])
        if code == "copd":
            finding = (
                "One lung cell line "
                + ("passed" if passed else "missed")
                + " at six hours."
            )
        elif code == "osteo":
            finding = f"{passed} of {total} blood cell donors cleared the gene target."
        else:
            finding = f"{passed} of {total} control lines cleared the gene target in developing nerve cells."
        if a["under_high"] == "False":
            finding += " This level exceeded the blood estimates."
        elif a["under_low"] != "True":
            finding += (
                " The lower blood estimate did not cover this level or was unknown."
            )
        text.append(
            f'<p><b>Other lab at {unit:g} µM</b> · {finding} <a href="{site(code)}#donor-check">See comparison</a></p>'
        )
    additions, more = context(r, code)
    text.extend(additions)
    if r["conditional"] == "1":
        text.append(
            "<p>Two lab readings fit in some other study groups. The gene change fell short.</p>"
        )
    if r["fixed_miss"] == "1":
        text.append("<p>A lower reading alone can’t make this pair pass.</p>")
    if r["result"] == "Too little data" and r["particle_pick"] == "1":
        more.append(
            "<p>One of the two original ParticleGAN runs put this medicine in its first ten.</p>"
        )
    if r["repeat"] == "Needs more readings" and "single plate" not in reason:
        more.append(
            "<p>We couldn’t repeat the comparison on two plates at each level.</p>"
        )
    if r["cell_note"]:
        more.append("<p><b>Other cell tests.</b> " + e(r["cell_note"]) + "</p>")
    more.extend(human_text(r, code, who, coverage))
    if more:
        label = (
            "Related human data"
            if r["human"] == "1" or r["updated"]["drug_studies"]
            else "More detail"
        )
        if r["human"] == "1" and r["cell_note"]:
            label = "Human and cell data"
        text.append(f"<details><summary>{label}</summary>{''.join(more)}</details>")
    text.append(
        f'<a class="rowlink" href="{e(r["link"])}" aria-label="Full result for {who}">Full result ↗</a></td>'
    )
    return "".join(text)


def comparisons():
    """Let a reader choose a reproducible contrast, with or without scripting."""
    margin = {
        (v["disease"], v["comparison"]): v
        for v in read("margins")
        if v["scenario"] == "Original"
    }
    proof = [
        v
        for v in read("fewest-tests")
        if v["scenario"] == "Original" and v["in_smallest_joint_miss_sets"] != "0"
    ]
    assert {v["name"] for v in proof} == {"colchicine", "tirbanibulin"} and len(
        proof
    ) == 2
    assert all(
        v["disease"] == "Osteoporosis"
        and v["smallest_joint_miss_sets"] == "colchicine|tirbanibulin"
        for v in proof
    )
    assert sum(int(v["coverage_readings"]) for v in proof) == 8
    assert [
        margin["Osteoporosis", k]["minimum_results_to_guarantee"]
        for k in ("regression", "search")
    ] == ["8", "10"]
    cards = []
    for d in ("Osteoporosis", "COPD", "Alzheimer’s"):
        values = [
            int(margin[d, k]["best_in_every_run"])
            for k in ("search", "regression", "swap")
        ]
        assert (
            values
            == {"Osteoporosis": [3, 3, 0], "COPD": [1, 0, 0], "Alzheimer’s": [1, 1, 0]}[
                d
            ]
        )
        cap = "Gain of two possible" if max(values) >= 2 else "Gain of two impossible"
        cards.append(f"""<article><p class="label">{cap}</p><h3>{e(d)}</h3>
        <dl><div><dt>ParticleGAN</dt><dd>{values[0]}</dd></div><div><dt>Simple model</dt><dd>{values[1]}</dd></div></dl></article>""")
    tests = read("comparisons-needed")
    pending = {(v["disease"], v["name"]): v for v in read("remaining-drugs")}
    questions = {
        "swap_251": ("Generated or measured cells? · Run 2", "Generated", "Measured"),
        "swap_22": ("Generated or measured cells? · Run 1", "Generated", "Measured"),
        "regression": (
            "Extra lab data? · Simple model",
            "With extra data",
            "Without extra data",
        ),
        "search_22": (
            "Extra lab data? · ParticleGAN 1",
            "With extra data",
            "Without extra data",
        ),
        "search_251": (
            "Extra lab data? · ParticleGAN 2",
            "With extra data",
            "Without extra data",
        ),
    }
    labels = {v: k for k, v in LABELS.items()}
    by_test = {(labels[v["disease"]], v["comparison"]): v for v in tests}

    def side(title, drug_names, disease):
        if not drug_names:
            return f"<div><h4>{title}</h4><p>None left to check.</p></div>"
        items = []
        for name in drug_names.split("|"):
            info = pending[disease, name]
            note = {
                "Add two levels": "Need both levels",
                "Add a second level": "Need a second level",
                "Add a second level and repeat the first": "Need another level and a repeat",
                "Verify exposure": "Check the blood level",
                "Check drug identity": "Verify the drug",
                "Two plates at both levels": "Studies disagree",
            }[info["missing"]]
            if info["support"]:
                note += " · growth data available"
            items.append(
                f'<li><a href="#{info["key"]}">{e(name.capitalize())}</a><span>{note}</span></li>'
            )
        return f"<div><h4>{title}</h4><ul>{''.join(items)}</ul></div>"

    panels = []
    for code in ("alz", "copd", "osteo"):
        for slug, (question, first, second) in questions.items():
            t = by_test[code, slug]
            same = int(t["shared"])
            d = t["disease"]
            misses = int(t["known_misses"])
            n = int(t["open_drugs"])
            assert n + misses == 2 * (10 - same)
            if same == 10:
                message = "Both chose the same ten drugs. They will finish tied on the number that pass, whatever the missing tests show."
                detail = ""
            else:
                message = f"{same} of 10 picks in common. "
                if misses:
                    message += (
                        "One other drug already fell short. "
                        if misses == 1
                        else f"{misses} other drugs already fell short. "
                    )
                message += f"{n} results could change which list wins."
                detail = f"""<div class="sides">{side(first, t["left_outstanding"], d)}{side(second, t["right_outstanding"], d)}</div>
                <p class="caption">The first list could finish up to {t["left_open"]} ahead or {t["right_open"]} behind. A tie is possible. We count the drugs that pass both original lab checks.</p>"""
            panels.append(
                f"""<article data-contrast="{code}-{slug}"><h3>{e(d)} · {question}</h3><p><b>{message}</b></p>{detail}</article>"""
            )
    options = "".join(
        f'<option value="{key}">{question}</option>'
        for key, (question, _, _) in questions.items()
    )
    studies = "".join(
        f'<option value="{c}">{LABELS[c]}</option>' for c in ("alz", "copd", "osteo")
    )
    return f"""
<section id="differences" aria-labelledby="which-results">
<h2 id="which-results">Could more data change which model we use?</h2>
<p class="intro">We asked each model to choose ten medicines, first without data from another lab, then with it. Could that give us <strong>at least two drugs that pass both lab checks</strong>? For ParticleGAN we need that gain in both runs.</p>
<div class="limits"><p class="label">Most extra passes possible in ten picks</p><div class="grid">{"".join(cards)}</div>
<p class="caption">These are best cases. There are no confirmed gains at the levels we could expect in blood. A tie is still possible in every study.</p></div>
<h3>Two results could settle this for osteoporosis</h3>
<p>If <a href="#CHEMBL107">colchicine</a> and <a href="#CHEMBL571546">tirbanibulin</a> both fall short for osteoporosis, neither model can reach the target. At high drug levels, both matched the gene pattern we wanted, but cell growth was low. They help us test the models. We have no evidence here that they prevent fractures.</p>
<details id="why-two"><summary>Why these two? What if one passes?</summary>
<p>The simple model can gain from colchicine, tirbanibulin and podofilox. In the second ParticleGAN run it can gain from colchicine, tirbanibulin and dabrafenib. Two misses in the shared pair leave each with only one possible gain. This is the only pair of misses that could settle both questions at once.</p>
<p>We need at least eight more gene readings to cover the two drugs, counting two plates at each of two levels. We have a growth check to reuse for colchicine. We still need one for tirbanibulin. Even one pass would leave the question open. To guarantee a two-drug lead we would need at least eight drug results in the right combination for the simple model or ten for ParticleGAN.</p>
<p><strong>We need different lists to show a convincing win.</strong> In the simple model and the second ParticleGAN run, just three chemical families could help. Even if all three went our way, a two-sided check that flips each family’s result gives a best possible p-value of 0.25. That falls short of our usual evidence standard. The first run alone cannot settle this.</p>
<p>Keeping earlier repeated misses at the same drug levels sets aside six readings on three other drugs. The same two results still matter most for ruling out the gain. <a href="margins.csv" download>All nine questions</a> · <a href="run-limits.csv" download>By run</a> · <a href="fewest-tests.csv" download>By drug</a></p>
</details>
<h3>What if we just want to know who wins by one?</h3>
<p>Shared picks cancel. <strong>Six of 15 comparisons are ties.</strong> In the other nine, <a href="#find" data-quick="deciding">46 drug and disease results</a> could affect the lead. For <a href="#find" data-quick="deciding_plan">six</a> we can reuse growth data.</p>
<details id="compare-lists" open>
<summary>See which drugs could decide each comparison</summary>
<div class="decider">
<div id="switchers" hidden>
<label>Disease<select id="pair-study">{studies}</select></label>
<label>What changed?<select id="pair-test">{options}</select></label>
</div>
<div id="contrasts" aria-live="polite" aria-atomic="true">{"".join(panels)}</div>
</div>
<p>For five of six ParticleGAN lists, swapping generated cell patterns for measured ones kept the same ten drugs. The sixth switched <a href="#find" data-quick="swap_gap">just one pick</a>. That limits any gain to one extra pass. Neither drug has passed both checks.</p>
<p class="caption">The two ParticleGAN runs used different starting points. For the cell swap we kept the learned weights fixed. For the extra lab comparison we trained again. A growth result can cover different levels than the original test. <a href="comparisons-needed.csv" download>All 15 comparisons</a> · <a href="remaining-drugs.csv" download>46 results to check</a></p>
</details>
</section>"""


def lab_panel():
    data = {(r["disease"], r["pool"]): r for r in read("lab-results")}
    lines = []
    for code, disease in LABELS.items():

        def line(name, pool, d=disease):
            r = data[d, pool]

            def dots(k):
                n = int(r[k])
                return f'<span class="ten"><span aria-hidden="true">{"●" * n}{"○" * (10 - n)}</span> {n}</span>'

            return f'<div class="chart-row"><span>{name}</span>{dots("without")}{dots("with_lab")}</div>'

        lines.append(f"""<article>
        <h3><a href="{site(code)}#borrow-cells">{disease}</a></h3>
        <div class="chart-row legend"><span>Test</span><span>Without</span><span>With</span></div>
        {line("First", "Original")}{line("Repeat", "10 µM")}</article>""")
    return f"""
<section id="added-lab" aria-labelledby="lab-title">
<h2 id="lab-title">Can another lab help us pick the right drugs to test?</h2>
<p class="intro"><b>The simple model improved only for osteoporosis.</b> We hid known results and asked a simple model to pick ten drugs, first without the extra lab and then with it. Each filled circle is a pick that met the gene target.</p>
<div class="grid findings lab-grid">{"".join(lines)}</div>
<p>For osteoporosis the labs used the same type of cell. The model found six matches instead of three. All six needed more drug than the blood estimates supported. Four also raised growth concerns.</p>
<p class="caption">We used <a href="#find" data-quick="extra_input">extra measurements for 528 drug and disease pairs</a> from leukemia cells. Each repeat comparison picks ten from drugs with enough plates. The repeat check reuses samples. We also ran ParticleGAN twice per disease. It showed no consistent advantage. <a href="lab-results.csv" download>Scores and group sizes</a></p>
</section>"""


def run():
    records = read("details")
    assert len(records) == 1051
    studies = defaultdict(dict)
    counts = Counter()
    coverage = {}
    for group in ("exams", "follow"):
        for r in read(group):
            if r["decision"] == "comparable":
                for a, b in (("first", "second"), ("second", "first")):
                    identifier = group, r["disease"], r[a], r[b]
                    assert identifier not in coverage
                    coverage[identifier] = r
    sources = {
        (r["disease"], r["key"]): r["result_in_groups"]
        for r in read("source-summary")
        if r["flagged"] == "1"
    }
    comparing = defaultdict(list)
    for x in read("donors"):
        if x["primary"] == "True" and x["enough"] == "True":
            comparing[x["disease"], x["key"]].append(x)
    latest = {(v["disease"], v["key"]): v for v in read("compare")}
    for r in records:
        r["updated"] = latest[r["disease"], r["key"]]
        r["extra_lab"] = sorted(
            comparing.get((r["disease"], r["key"]), []), key=lambda a: float(a["level"])
        )
        r["source_check"] = sources.get((r["disease"], r["key"]), "")
        block = studies[r["key"]]
        assert r["disease"] not in block
        block[r["disease"]] = r
        counts.update(flaglist(r).split())
    assert len(studies) == 593 and counts["two_levels"] == 64
    rows = []
    for key, items in studies.items():
        item = next(iter(items.values()))
        values = "".join(
            card(items.get(label), code, coverage) for code, label in LABELS.items()
        )
        rows.append(
            f'<tr id="{e(key)}" tabindex="-1"><th scope="row">{e(item["name"].capitalize())}<small>{e(key)}</small></th>{values}</tr>'
        )
    filters = [
        ("gap", "Too little data"),
        ("deciding", "Could change a model comparison"),
        ("deciding_plan", "Could change it, with growth data"),
        ("swap_gap", "Generated versus measured cells"),
        ("search_gap", "Extra lab, ParticleGAN"),
        ("regression_gap", "Extra lab, simple model"),
        ("confirmed_hit", "Gene match on both checks"),
        ("first_hit", "First gene match"),
        ("repeat_hit", "Repeat gene match"),
        ("new_bone", "Recovered osteoporosis test"),
        ("bone_match", "Recovered gene match"),
        ("bone_fit", "Recovered match in blood range"),
        ("extra_counts", "Recovered counts for missing tests"),
        ("three_patterns", "Compared across three diseases"),
        ("extra_input", "Extra lab used by model"),
        ("miss", "Fell short"),
        ("mixed", "Studies disagree"),
        ("fits", "Growth data still usable"),
        ("two_labs", "Two labs with stronger support"),
        ("separate", "Different model picks"),
        ("nearby", "Followed near both levels"),
        ("pg_fit", "Plan and ParticleGAN pick"),
        ("people_fit", "Plan and human data"),
        ("shared", "Same levels across diseases"),
        ("put_aside", "Earlier plans set aside"),
        ("fresh", "Six new study comparisons"),
        ("stress", "Stricter study check"),
        ("groups", "Study group measurements"),
        ("miss_any", "Blood data alone can’t help"),
        ("need_two", "Two new levels needed"),
        ("need_one", "One new level needed"),
        ("repeat_only", "Only repeats for coverage"),
        ("verify", "Check blood or identity first"),
        ("people_now", "Human data for open cases"),
        ("trial_now", "Trial data for open cases"),
        ("trial_detail", "Only a narrower trial result"),
        ("late", "Delayed warning"),
        ("time_pair", "Time series at two levels"),
        ("two_readouts", "Two cell signals compared"),
        ("form", "Original drug form uncertain"),
        ("listed", "Open cases on model lists"),
        ("two_levels", "Earlier growth plans"),
        ("overlap", "Earlier growth and trials or surveys"),
        ("pp", "Earlier growth and ParticleGAN"),
        ("fixed_miss", "One more cannot rescue"),
        ("conditional", "Fits some other groups"),
        ("new", "New blood evidence"),
        ("extra_lab", "Separate gene test"),
        ("extra_gap", "Incomplete with separate gene test"),
        ("human", "Earlier human matches"),
        ("trial_link", "Earlier trial matches"),
        ("survey", "Comparable survey groups"),
        ("cell_test", "Other cell tests"),
        ("alone", "Missing in earlier searches"),
        ("particle_pick", "ParticleGAN pick"),
        *(("g-" + k, v) for k, v in LABEL_GAP.items()),
    ]
    options = "".join(
        f'<option value="{kind}">{label} ({counts[kind]})</option>'
        for kind, label in filters
    )
    names = "".join(f'<option value="{k}">{v}</option>' for k, v in LABELS.items())
    cards = "".join(summary(k, records) for k in LABELS)
    model_rows = "".join(
        '<tr><th scope="row">'
        + name
        + " · "
        + task
        + "</th><td>"
        + str(n)
        + "</td><td>"
        + str(vals[0])
        + "</td><td>"
        + str(vals[1])
        + "</td><td>"
        + str(vals[2])
        + " / "
        + str(vals[3])
        + "</td></tr>"
        for name, task, n, _, vals in results()
    )

    def bar(n):
        return f'<div class="scale"><b>{n} of 528</b> list comparisons<span aria-hidden="true"><i style="width:{100 * n / 528:.4f}%"></i></span></div>'

    gaps = "".join(
        f'<div class="block"><strong>{counts[k]}</strong><span><a href="#find" data-quick="{k}">{v}</a> {note}</span></div>'
        for k, v, note in [
            ("need_two", "Two new levels", "No usable reading in range."),
            ("verify", "Blood or identity check", "We can’t choose the levels yet."),
            ("need_one", "One new level", "An existing result may also need a repeat."),
            (
                "repeat_only",
                "Repeat tests",
                "Two levels are available in the individual samples.",
            ),
        ]
    )
    html = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Look up 593 existing medicines for COPD, osteoporosis and Alzheimer’s. See which lab tests fell short and which comparisons still need measurements.">
<title>Did we find an existing medicine worth pursuing? · DiffLab</title>
<style>*{{box-sizing:border-box}}
:root{{--ink:#112b36;--muted:#465f69;--sea:#086655;--line:#d3dfdf;--bg:#f4f7f6;--warm:#8b370b;--blue:#145499;--soft:#e1f1ee}}
html{{font:100%/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:#fff}}
body,h1,h2,h3,p,figure{{margin:0}}
main,header>div,footer>div{{max-width:72rem;margin:auto;padding:0 1.45rem}}
header{{background:#102e37;color:#fff}}
header>div{{padding-top:1.7rem;padding-bottom:2.25rem}}
.brand{{display:flex;align-items:center;justify-content:space-between;gap:.6rem;color:#c4e4df;font-size:.9rem;font-weight:600}}
.brand a,header a{{color:#dcf8f4}}
h1,h2,h3{{line-height:1.14;letter-spacing:-.035em;text-wrap:balance}}
h1{{font-size:clamp(2.1rem,4vw,3.8rem);margin:1.6rem 0 .9rem;max-width:23ch}}
header p{{color:#deecef;font-size:clamp(1rem,1.6vw,1.24rem);max-width:68ch}}
a{{color:var(--blue);text-decoration-thickness:.072em;text-underline-offset:.18em}}
a:hover,summary:hover{{text-decoration-thickness:.14em}}
a:focus-visible,input:focus-visible,select:focus-visible,button:focus-visible,summary:focus-visible,[tabindex="-1"]:focus-visible{{outline:3px solid #ba5500;outline-offset:3px}}
header a:focus-visible,footer a:focus-visible{{outline-color:#ffcb64}}
nav{{margin-top:1.4rem;display:flex;gap:.8rem 1.4rem;align-items:center;flex-wrap:wrap;font-weight:630}}
nav>a:first-child{{color:#12313c;background:#a4eacf;padding:.63rem 1.08rem;border-radius:6px;text-decoration:none}}
h2{{font-size:clamp(1.55rem,2.5vw,2.1rem);margin:0 0 .75rem}}
h3{{font-size:1.25rem}}
section{{margin-top:2rem;scroll-margin:1rem}}
.intro{{max-width:76ch;color:var(--muted);font-size:1.04rem;margin:.55rem 0 1rem}}
.split{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}}
.summary{{border:1px solid var(--line);border-radius:12px;padding:1.1rem 1.25rem;position:relative}}
.summary h3{{display:flex;align-items:baseline;justify-content:space-between;gap:.5rem;flex-wrap:wrap}}
.summary h3 span{{font-weight:500;font-size:.9rem;color:var(--muted);letter-spacing:0}}
.summary p{{font-size:.97rem;margin:.85rem 0 .3rem}}
.meter{{display:flex;background:#708493;height:.6rem;overflow:hidden;border-radius:4px;margin:1.1rem 0 .85rem}}
.meter i{{background:#a94d19}}
.meter b{{background:#255fb1;min-width:3px}}
.counts{{display:flex;gap:.35rem;flex-wrap:wrap;justify-content:space-between;color:var(--muted);font-size:.9rem}}
.counts b{{font-size:1.26rem;line-height:1;margin-right:.2rem;font-variant-numeric:tabular-nums}}
.counts span:first-child,.miss .verdict{{color:var(--warm)}}
.mixed .verdict,.counts .mixed{{color:var(--blue)}}
.caption{{font-size:.88rem;color:var(--muted);margin-top:.8rem}}
h2+p a{{font-weight:600}}
.slim{{display:grid;grid-template-columns:1.02fr 1fr;gap:2.8rem;align-items:start;margin:2.2rem 0 1.6rem}}
.steps{{background:#ecf5f2;border-radius:12px;padding:1.2rem 1.4rem}}
.steps p{{margin-top:.75rem}}
.rows{{display:grid;gap:.6rem;margin:.85rem 0}}
.block{{display:grid;grid-template-columns:3.4rem auto;gap:.55rem;align-items:center;border-top:1px solid var(--line);padding-top:.5rem}}
.block strong{{font-size:1.6rem;color:var(--sea);font-variant-numeric:tabular-nums}}
.block span{{line-height:1.36}}
section>details{{border-top:1px solid var(--line);padding:.9rem 0}}
summary{{cursor:pointer;font-weight:670;color:#164e71}}
section>details summary{{font-size:1.15rem}}
details[open]>summary{{margin-bottom:.75rem}}
details p{{margin-top:.65rem;max-width:75ch}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.6rem}}
.grid p{{font-size:.97rem}}
.smalltable{{font-variant-numeric:tabular-nums;text-align:right;max-width:46rem}}
.smalltable th,.smalltable td{{padding:.5rem;border-bottom:1px solid var(--line)}}
.smalltable th:first-child{{text-align:left}}
.label{{font-size:.82rem;letter-spacing:.075em;text-transform:uppercase;font-weight:680;color:var(--sea);margin:.5rem 0}}
form{{background:var(--bg);border:1px solid var(--line);display:grid;grid-template-columns:1.2fr 1fr 1.3fr auto;align-items:end;gap:.9rem;padding:1rem;border-radius:10px;margin-top:1.2rem}}
label{{display:block;font-size:.86rem;font-weight:650;min-width:0}}
input,select,button{{display:block;font-weight:400;line-height:1.2;font-family:inherit;font-size:1rem;background:#fff;color:var(--ink);border:1px solid #8099a2;border-radius:5px;min-height:2.78rem;max-width:100%;width:100%;margin-top:.25rem;padding:.5rem}}
button{{background:var(--sea);color:#fff;font-weight:680;cursor:pointer;padding:0 1.05rem;border-color:var(--sea)}}
[hidden]{{display:none!important}}
#count{{color:var(--muted);font-weight:610;margin:1rem 0}}
table{{border-collapse:collapse;width:100%}}
#lookup{{table-layout:fixed;overflow-wrap:anywhere}}
#lookup th,#lookup td{{padding:1rem .9rem;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}}
#lookup thead th{{background:#183f4b;color:white;padding:.8rem .9rem;position:sticky;top:0;z-index:1}}
#lookup thead th:first-child{{width:19%}}
#lookup tbody th{{font-size:1.06rem}}
#lookup tbody th small{{display:block;font-size:.8rem;font-weight:460;color:var(--muted);margin-top:.35rem}}
#lookup td{{font-size:.92rem;line-height:1.46}}
#lookup td p{{margin:.38rem 0 .48rem}}
#lookup td p.tip{{font-weight:620;color:var(--sea)}}
#lookup td details{{margin:.6rem 0}}
#lookup td details summary{{font-size:.88rem}}
#lookup td details p{{font-size:.9rem}}
#lookup .absent,.absent span{{color:var(--muted);font-weight:430}}
#lookup tr:target,#lookup tr:focus{{background:#fff5cf}}
.verdict{{font-weight:720}}
.phone{{display:none}}
#lookup a{{display:inline-block;padding:.16rem 0}}
footer{{margin-top:2rem;padding:1.5rem 0;background:#102e37;color:#e6f2f4}}
footer a{{color:#a4eacf}}
footer p+p{{margin-top:.55rem}}
#return{{position:fixed;right:1rem;bottom:1rem;background:#153e4b;color:white;padding:.6rem 1rem;border-radius:6px;z-index:3;font-weight:600}}
@media(max-width:950px){{
 .split,.grid{{grid-template-columns:1fr}}
 .split{{gap:.7rem}}
 .grid{{gap:.9rem}}
 .summary{{padding:.9rem 1rem}}
 .summary p{{margin-bottom:0}}
 .slim{{gap:1.3rem}}
 form{{grid-template-columns:1fr 1fr}}
}}
@media(max-width:740px){{
 main,header>div,footer>div{{padding-left:1rem;padding-right:1rem}}
 header>div{{padding-top:1.1rem;padding-bottom:1.5rem}}
 nav{{font-size:.94rem;gap:.8rem}}
 .slim{{grid-template-columns:1fr}}
 h1{{font-size:clamp(1.92rem,7vw,2.8rem);margin-top:1.15rem}}
 .counts{{font-size:.86rem}}
 .caption{{font-size:.91rem}}
 .steps{{padding:1rem}}
 .brand{{font-size:.82rem}}
 #lookup thead{{position:absolute;overflow:hidden;clip-path:inset(50%);width:1px;height:1px}}
 #lookup,#lookup tbody,#lookup tr,#lookup th,#lookup td{{display:block}}
 #lookup tr{{border:1px solid var(--line);border-radius:8px;margin:0 0 1.2rem;scroll-margin:1rem}}
 #lookup tbody th{{background:#edf4f3;font-size:1.16rem;border-radius:8px 8px 0 0}}
 #lookup th,#lookup td{{padding:.85rem}}
 #lookup td:last-child{{border:none}}
 #lookup .absent{{display:none}}
 #lookup td{{font-size:.97rem}}
 .phone{{display:block;font-weight:620;margin-bottom:.2rem}}
 .smalltable{{font-size:.83rem;line-height:1.3}}
 .smalltable td,.smalltable th{{padding:.38rem .22rem}}
 .smalltable thead th{{font-size:.76rem}}
}}
@media(max-width:540px){{
 form{{grid-template-columns:1fr;gap:.6rem}}
 .grid p{{font-size:1rem}}
 .steps p{{font-size:.97rem}}
 select{{padding:.35rem}}
 #return{{bottom:.65rem;right:.6rem;font-size:.88rem}}
}}
@media print{{form,#return,nav{{display:none}}tr{{break-inside:avoid}}#lookup thead th{{position:static;background:#fff;color:#000}}}}
.dim{{background:#f2f5f6}}.dim .verdict{{color:var(--muted)}}#lookup td[data-tags]:not(.dim){{background:#fff}}#lookup tr:target td[data-tags]{{background:#fffae5}}#lookup .dim:before{{content:"Other result";display:block;font-size:.8rem;font-weight:580;color:var(--muted)}}#lookup tr[id]{{scroll-margin-top:5.2rem}}
@media(max-width:740px){{#lookup td.dim{{display:none}}#lookup td[data-tags]:not(.dim){{border-radius:0 0 7px 7px}}#lookup tr[id]{{scroll-margin-top:.7rem}}}}.short{{display:none}}@media(max-width:540px){{.normal{{display:none}}.short{{display:revert}}.smalltable thead th{{font-size:.8rem}}.smalltable th{{padding:.36rem .32rem}}}}
section#changes,section#priority{{margin:2.1rem 0}}
.priorities>article,.findings>article{{display:flex;flex-direction:column;border-top:3px solid var(--sea);padding:.85rem 0 .1rem}}
.findings>article{{border-top:1px solid var(--line)}}
.priorities h3,.findings h3{{margin:.25rem 0}}
.priorities p,.findings p{{margin:.4rem 0}}
.scale{{margin-top:auto;font-size:.91rem;color:var(--muted);font-variant-numeric:tabular-nums;padding:.8rem 0}}
.scale span{{height:10px;display:block;background:#dce5e5;border-radius:3px;margin-top:.32rem}}
.scale i{{display:block;height:100%;background:#17567c;border-radius:3px}}
.scale b{{color:var(--ink)}}
.block a{{font-weight:600}}
#lookup a{{overflow-wrap:anywhere}}
#lookup tbody tr:focus{{outline-offset:-3px}}
footer a:focus-visible{{outline-color:#ffcb64}}
@media(max-width:950px){{.findings,.priorities{{gap:.4rem}}.priorities>article,.findings>article{{padding:.7rem 0 .2rem}}}}
.decider{{border-radius:12px;border:1px solid var(--line);background:var(--bg);padding:clamp(.7rem,2vw,1.4rem)}}
#switchers,.sides{{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}}
#switchers{{grid-template-columns:1fr 2fr;margin-bottom:1.2rem}}
#contrasts h3{{font-size:1rem;font-weight:550;color:var(--muted);letter-spacing:0}}
#contrasts article:not([hidden])~article:not([hidden]){{padding-top:1rem;margin-top:1rem;border-top:1px solid var(--line)}}
#contrasts p{{max-width:unset}}
.limits{{margin:1.4rem 0 2rem}}
.limits .grid{{margin:.25rem 0 .65rem}}
.limits article{{padding:1rem 1.2rem;border:1px solid var(--line);border-radius:12px}}
.limits article:first-child{{background:#edf8f5;border-color:#8eb9b5}}
.limits article h3{{margin:.2rem 0 .6rem}}
.limits article .label{{font-size:.76rem;margin:0}}
.limits dl{{margin:0}}
.limits dl div{{display:flex;align-items:baseline;justify-content:space-between;gap:.5rem;padding:.3rem 0;border-top:1px solid var(--line)}}
.limits dd{{margin:0;font-size:1.18rem;font-variant-numeric:tabular-nums;font-weight:700}}
#why-two{{margin:1rem 0 1.8rem}}
#contrasts h4{{font-weight:700;margin:0}}
.sides{{margin-top:.9rem;gap:.9rem}}
.sides div{{background:#fff;border-radius:8px;border:1px solid var(--line);padding:.8rem 1rem}}
.sides ul{{list-style:none;padding:0;margin:0}}
.sides li{{margin:.5rem 0 .25rem;overflow-wrap:anywhere}}
.sides li span{{display:block;color:var(--muted);font-size:.94rem}}
.chart-row{{display:grid;grid-template-columns:3.6rem 1fr 1fr;gap:.5rem;align-items:center;margin-top:.25rem;font-size:.93rem}}
.chart-row.legend{{margin-top:.8rem;color:var(--muted);font-size:.9rem}}
.ten{{font-weight:700;font-variant-numeric:tabular-nums}}
.ten span{{font:14px monospace;color:#345673;margin-right:.24rem}}
.ten:last-child span{{color:#00634e}}
.lab-grid{{margin-bottom:1.1rem}}.lab-grid article{{padding-top:.6rem}}
@media(max-width:1090px){{.lab-grid{{grid-template-columns:1fr}}.chart-row{{max-width:25rem}}}}
@media(max-width:740px){{.sides,#switchers{{grid-template-columns:1fr;gap:.55rem}}.sides div{{padding:.6rem .85rem}}}}
@media(max-width:370px){{.ten span{{display:block;font-size:12px}}.chart-row{{gap:.25rem;grid-template-columns:3.1rem 1fr 1fr}}}}
</style>
<header><div>
<div class="brand"><b>DiffLab · Drug research</b><span>17 Dec 2026</span></div>
<h1>We found no new treatment to recommend.</h1>
<p>We checked 593 medicines for COPD, osteoporosis and Alzheimer’s. None reliably passed both lab checks. We found a way to compare our models with far fewer missing tests.</p>
<nav aria-label="Report"><a href="#find">Look up a medicine ↓</a><a href="#differences">Which tests matter?</a><a href="#added-lab">Did more data help?</a><a href="#next">Missing tests</a><a href="#people">Results in people</a></nav>
</div></header>
<main>
<section aria-labelledby="headline">
<h2 id="headline">How did the medicines do?</h2>
<p class="intro">A drug had to shift gene activity in the direction we wanted at two levels that could plausibly be reached in blood. Cells also had to keep growing. A lab result alone can’t show that people will benefit.</p>
<div class="split">{cards}</div>
<p class="caption">A medicine can appear in more than one disease. Of 1,051 comparisons, 340 fell short, 710 need more data and one depended on the study. Select a disease for its full report.</p>
</section>
{comparisons()}
{lab_panel()}
<section id="changes" aria-labelledby="new-title">
<h2 id="new-title">What could we recover?</h2>
<p class="intro">A measurement from another lab can fill a gap. We kept each source separate so we could see when the answer changed.</p>
<div class="grid findings">
<article><h3><a href="#find" data-quick="new_bone">100 missing bone tests</a></h3><p>We recovered 100 of 143 missing results. <a href="#find" data-quick="bone_match">Nine</a> matched. Just <a href="#find" data-quick="bone_fit">linezolid and probenecid</a> matched within the blood estimate. Both missed at lower levels.</p></article>
<article><h3><a href="#find" data-quick="extra_counts">14 gaps with cell counts</a></h3><p>Images supplied growth information at two relevant levels for ten COPD and four osteoporosis comparisons. None of the paired first gene readings matched.</p></article>
<article><h3><a href="#find" data-quick="confirmed_hit">12 of 70 held up</a></h3><p>Of <a href="#find" data-quick="first_hit">70 initial gene matches</a> at the high level, 55 missed on repeat and three lacked repeats. Only colchicine and pralatrexate also matched on repeat near a tenth of that level. Both had growth warnings.</p></article>
</div>
<p class="caption">These are separate checks. The same medicine can appear more than once.</p>
<div class="grid findings">
<article><h3><a href="#find" data-quick="fresh">6 new comparisons</a></h3><p>Three for COPD and three for osteoporosis. We could check two levels within specific study groups. All six missed the gene target.</p><p><a href="#find" data-quick="stress">Only two</a> still fit if we require ten people, repeated lab readings and half the estimated free amount.</p></article>
<article><h3><a href="#CHEMBL1431">35 estimates, one test</a></h3><p>For Alzheimer’s, 35 blood estimates covered the same metformin concentration. Only one of five plates showed the gene change.</p><p><a href="{site("alz")}#study-peaks">See the missing second test</a></p></article>
<article><h3><a href="#find" data-quick="two_readouts">217 extra checks</a></h3><p>For 217 open questions we could compare two other signals in cells. None held up after the extra checks.</p><p>Looking later also revealed <a href="#find" data-quick="late">13 delayed warnings</a> across all three searches.</p></article>
</div>
<p class="caption">The blood search used 235 distinct measurements from 37 studies. The same group can inform several diseases, and visits can include the same people. These checks leave the original results unchanged.</p>
</section>
<section id="next" class="slim" aria-label="What we can measure">
<div>
<h2>What’s missing in the 710?</h2>
<p>We checked what it would take to measure the gene change twice at each of two drug levels.</p>
<div class="rows">{gaps}</div>
<p class="caption">This count includes usable individual samples. It estimates the work needed to fill a gap. A repeat on the same cells supplies no new donors.</p>
</div>
<div class="steps">
<h2>Which tests would help?</h2>
<p><strong><a href="#find" data-quick="fits">32 comparisons</a> can reuse existing growth data.</strong> Each still needs both gene readings. <a href="#find" data-quick="two_labs">Eleven</a> have stronger support from two labs. A second lab measured cell energy as a check on growth.</p>
<p><a href="#find" data-quick="shared">Five medicines</a> have a pair of levels we can reuse across diseases. Each cell type needs its own tests.</p>
<p><a href="#find" data-quick="people_fit">Ten plans</a> also have related trial or survey data. These may involve other conditions. No plan here justifies taking a drug.</p>
</div>
</section>
<section id="priority" aria-labelledby="priority-title">
<h2 id="priority-title">Which measurements would tell us most?</h2>
<p class="intro">In an earlier analysis we compared 33 lists of ten medicines for each disease. Some lists chose a drug and others left it out. A lab result for that drug would help us compare those lists.</p>
<div class="grid priorities">
<article><span class="label">COPD</span><h3><a href="#CHEMBL744">Riluzole</a></h3><p>Two labs have growth information. We also checked for later problems close to both proposed levels. We still need the two gene readings and evidence about damaged airways.</p>{bar(90)}</article>
<article><span class="label">Osteoporosis</span><h3><a href="#CHEMBL2028663">Dabrafenib</a></h3><p>One lab has growth data. A second lab could check growth while the missing gene readings are measured. We don’t know whether the drug prevents fractures.</p>{bar(182)}</article>
<article><span class="label">Alzheimer’s</span><h3><a href="#CHEMBL1274">Nilutamide</a></h3><p>Two labs have growth information. We lack gene measurements at the proposed levels and evidence that enough drug reaches the brain.</p>{bar(230)}</article>
</div>
<p class="caption">The bars show how many pairs of lists disagree on including the drug. They do not measure the chance of benefit. Each disease has 528 pairs of lists, many with overlapping picks. Even all <a href="#find" data-quick="separate">ten useful comparisons</a> would leave other unknowns.</p>
<p><strong>What about evidence in people?</strong> For <a href="#CHEMBL255863">nilotinib</a> we found direct measurements. A small Alzheimer’s study measured enough in spinal fluid to cover both proposed lab tests. It found no clear benefit for daily function. Eight of 37 people were missing from the one-year comparison. <a href="{site("alz")}#nilotinib">See the trial results</a></p>
</section>
<section id="donors" aria-labelledby="donors-title">
<h2 id="donors-title">Did the gene results hold up in another lab?</h2>
<p class="intro">We checked <a href="#find" data-quick="extra_lab">81 comparisons</a>, including <a href="#find" data-quick="extra_gap">59 that were missing data</a>. For only six of those 59 did we find a test within the earlier lower blood estimate. None supplied a complete pair under the original conditions.</p>
<div class="steps"><p><strong>COPD</strong> · Vorinostat and nadolol passed at six hours. Both missed at 24 hours in the other lab. <a href="{site("copd")}#donor-check">See 25 medicines</a></p>
<p><strong>Osteoporosis</strong> · Only one of three donors passed with azacitidine. Colchicine and midostaurin passed in three, at levels about 100 times the blood estimates. A wider check also flagged pitavastatin at about 1,000 times one estimate. <a href="https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/donor_check/FRACTURES.md">Why we can’t tell whether it prevents fractures</a></p>
<p><strong>Alzheimer’s</strong> · Vorinostat moved the genes in the right direction in 12 control lines, but only two passed. A follow-up in neurons found zero passes in eight paired cultures from two lines at the same concentration. <a href="{site("alz")}#donor-check">See 21 medicines</a></p></div>
<p class="caption">These studies used blood cells, developing nerve cells or a lung cancer line. They tell us about gene changes. None measured treatment benefit in people.</p>
</section>
<section id="people" aria-labelledby="people-title">
<h2 id="people-title">Did people do better?</h2>
<p class="intro">We linked <a href="#find" data-quick="people_now">126 incomplete comparisons</a> to a trial or survey. Of those, <a href="#find" data-quick="trial_now">104</a> had a related trial result. Many covered a different condition. We also compared people who used different drugs for similar reasons. We could follow 23 of 68 pairs over time. None passed all our checks.</p>
<div class="grid">
<article><h3>Breathing and activity</h3><p>Atorvastatin users reported less new trouble on stairs than simvastatin users. The difference shrank when we checked the same people for walking problems, where the direction reversed. Lung tests looked similar.</p><p><a href="{site("copd")}follow.html">Stairs and walking ↗</a></p></article>
<article><h3>Fractures</h3><p>We could compare fracture records for only three of 18 pairs. None showed a clear advantage. The rest had too few users or too few fractures to tell.</p><p><a href="{site("osteo")}follow.html">Fracture comparisons ↗</a></p></article>
<article><h3>Everyday memory</h3><p>Pantoprazole users recalled 1.4 more words out of ten than omeprazole users. A separate survey that followed 2,829 people found no clear difference in new memory or decision problems.</p><p><a href="{site("alz")}follow.html">Memory follow-up ↗</a></p></article>
</div>
<p class="caption">The surveys describe groups of users. Other differences between groups can explain the results. These findings give no reason to start or change medication.</p>
</section>
<section aria-label="How we checked">
<details id="old-plans">
<summary>Why did the list of possible tests change?</summary>
<p>Of <a href="#find" data-quick="two_levels">64 earlier plans</a>, five depended on the study. We put those aside and found two other options. That left 61 to check. We kept 29 at the same levels and moved three lower. For 18 we couldn’t find a suitable pair. Eleven still need a blood check.</p>
<p>Of today’s 32 plans, 31 came from the earlier 64. Docetaxel for COPD is the addition. The <a href="#find" data-quick="put_aside">other 33 earlier plans</a> remain on hold.</p>
<p>Among the original 64, <a href="#find" data-quick="overlap">14</a> had related human data in our first search. The current plan and trial filters use the later review.</p>
</details>
<details id="blood">
<summary>Could better blood data settle the missing comparisons?</summary>
<p>In <a href="#find" data-quick="miss_any">395 of 710</a> the available pairs fell short at every possible blood level. In 299 there is only one usable gene concentration. Six need a drug identity check. The other ten have pairs that cleared the gene target, often at very high levels. Eight lack a growth check. The remaining two didn’t hold up when smoking history was considered.</p>
<p>Of the <a href="#find" data-quick="listed">212 incomplete questions on model lists</a>, none has an existing pair that could pass both checks just by changing the blood estimate. More medicine could be harmful.</p>
<p>Four earlier misses need a <a href="#find" data-quick="form">check on which chemical reached blood</a>. If we hold these aside, 336 fell short, one was mixed and 714 lack data. The corresponding products in blood also missed the gene target.</p>
</details>
<details id="models">
<summary>Did ParticleGAN help us find better candidates?</summary>
<p><strong>We saw no consistent advantage.</strong> In our earlier search the cell swap kept all ten picks on five of six lists and nine on the other. See <a href="#differences">the new comparison using the extra lab</a> for a separate check. More data on the same medicines cannot separate identical choices. We trained ParticleGAN to combine 16 scores and asked it to rank medicines side by side. Each model picked ten. The table counts gene changes that showed up again on other plates. A repeat is useful for checking a prediction, even if the level was too high for people.</p>
<p class="short">Base is regression. Cell is CellGemma. GAN shows the two ParticleGAN runs.</p>
<table class="smalltable"><caption class="label">Repeat results in ten picks</caption>
<thead><tr><th scope="col">Study and level</th><th scope="col">Drugs</th><th scope="col"><span class="normal">Regression</span><span class="short">Base</span></th><th scope="col"><span class="normal">CellGemma</span><span class="short">Cell</span></th><th scope="col"><span class="normal">ParticleGAN<br>runs 1 / 2</span><span class="short">GAN<br>1 / 2</span></th></tr></thead>
<tbody>{model_rows}</tbody></table>
<p>Google’s CellGemma found all four lower-level bone signals. Three came with low growth and one lacked a growth test. The two high-level COPD runs needed a retry with the training order reversed. “Lower” uses each drug’s highest repeated level below the high test.</p>
</details>
<details id="past"><summary>What did the earlier blood studies resolve?</summary>
<p><strong><a href="#find" data-quick="new">14 comparisons</a> gained blood measurements.</strong> One, benzydamine for COPD, could be assessed and fell short. In ten others every lab test was higher than even the total drug in blood. Three still need information about the share free from blood proteins.</p>
<p>For <a href="#find" data-quick="conditional">15 other comparisons</a>, some study groups had enough drug in blood for two readings to fit. Each pair fell short. These stay incomplete because other studies still put the levels too low.</p>
<p>We checked the primary studies for units and the chemical form. Two catalogue entries made drug concentrations look 1,000 times too high. Treating all drug in blood as free also produced a misleading ParticleGAN signal for tivozanib.</p>
</details>
<details><summary>What do these results cover?</summary>
<p>These are research screens for existing medicines. We matched ingredients to US and Canadian product records. Availability can vary, and a listing alone does not tell us if a medicine helps. A failed cell test cannot rule out a clinical benefit. None of these tests establishes repair of lung, bone or brain tissue.</p>
<p>Growth had to reach at least 80% of the untreated comparison at similar levels. Repeated plates help check a measurement. They do not add more people or independent donors.</p>
<p>We kept evidence from related cell tests, trials and surveys separate. Older filters preserve the results of narrower searches. Related trials can involve other conditions and outcomes. The clinical reports explain how the groups and outcomes were chosen.</p>
</details>
</section>
<section id="find" aria-labelledby="search-title">
<h2 id="search-title">Look up a medicine</h2>
<p class="intro">Search by name or ChEMBL ID. Filter counts are drug and disease comparisons across all three searches. The link keeps the selected filters when you share it.</p>
<form id="filters" hidden>
<label>Medicine or ID<input id="query" type="search" autocomplete="off" placeholder="Try benzydamine"></label>
<label>Disease<select id="disease"><option value="">All three diseases</option>{names}</select></label>
<label>Result or next test<select id="kind"><option value="">All results</option>{options}</select></label>
<button type="reset">Clear</button>
</form>
<noscript><p>All medicines are listed below. Use Find in your browser to look up a name.</p></noscript>
<p id="count" role="status" aria-atomic="true">593 medicines · 1,051 comparisons</p>
<table id="lookup" aria-label="Results by medicine and disease">
<thead><tr><th scope="col">Medicine</th><th scope="col">COPD</th><th scope="col">Osteoporosis</th><th scope="col">Alzheimer’s disease</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<a href="#find" id="return" hidden>Back to search ↑</a>
</section>
</main>
<footer><div><p>DiffLab · Existing medicines · Research only</p><p><a href="compare.csv" download>Download 1,051 comparisons</a> · <a href="remaining-drugs.csv" download>Get the 46 open results</a> · <a id="download" href="https://difflabai.github.io/copd-perturb-gan/searches/three-searches.zip" download>Get the offline report, data and code</a></p><p>Full disease reports and external studies open online.</p><p><a href="#headline">Back to results ↑</a></p></div></footer>
<script>const id=s=>document.getElementById(s)
const aPair=id('pair-study'),whichTest=id('pair-test')
function showPair(){{
 const opt=aPair.value+'-'+whichTest.value
 for(const el of document.querySelectorAll('[data-contrast]'))el.hidden=el.dataset.contrast!==opt
}}
for(const ctrl of [aPair,whichTest])ctrl.addEventListener('change',showPair)
showPair()
id('switchers').hidden=false
const form=id('filters'),q=id('query'),d=id('disease'),choice=id('kind'),panel=id('lookup')
const records=Array.from(panel.tBodies[0].rows,r=>({{row:r,term:(r.id+' '+r.cells[0].firstChild.textContent).toLowerCase(),cells:Array.from(r.querySelectorAll('[data-tags]'),c=>({{cell:c,code:c.dataset.study,tags:c.dataset.tags.split(' ')}}))}}))
function apply(){{
 const term=q.value.trim().toLowerCase(),kind=choice.value,code=d.value
 let matches=0,n=0
 for (const {{row,term:txt,cells}} of records){{
  const nameOK=txt.includes(term)
  let found=false
  for(const {{cell,code:c,tags}} of cells){{
   const use=nameOK&&(!code||c===code)&&(!kind||tags.includes(kind))
   if(use){{found=true;matches++}}
   cell.classList.toggle('dim',!!(code||kind)&&!use)
  }}
  if(found)n++
  row.hidden=!found
 }}
 const noun=(v,word)=>v.toLocaleString('en-US')+' '+word+(v===1?'':'s')
 id('count').textContent= n?noun(n,'medicine')+' · '+noun(matches,'matching comparison')+((code||kind)&&matchMedia('(min-width:741px)').matches?' · Other results shown for context':''):'No matching comparisons. Try a different filter or clear your search.'
}}
function sync(){{
 const src=new URLSearchParams()
 if(choice.value)src.set('show',choice.value)
 if(d.value)src.set('disease',d.value)
 const anchor=src.size?'#find?'+src.toString():'#find'
 history.replaceState(null,'',anchor)
}}
function restore(){{
 if(!location.hash.startsWith('#find?'))return false
 const src=new URLSearchParams(location.hash.split('?')[1])
 const set=(fld,name)=>{{const v=src.get(name)||'';fld.value=[...fld.options].some(o=>o.value===v)?v:''}}
 set(choice,'show');set(d,'disease');q.value='';apply()
 return true
}}
form.hidden=false
q.addEventListener('input',apply)
for(const field of [d,choice])field.addEventListener('change',()=>{{apply();sync()}})
form.addEventListener('submit',ev=>{{ev.preventDefault();apply()}})
form.addEventListener('reset',()=>requestAnimationFrame(()=>{{apply();sync();q.focus()}}))
function go(){{
 const t=restore()?id("find"):id(location.hash.slice(1))
 if (t?.matches("details")) t.open=true
 if(t?.matches('tr[id]')){{
  if(t.hidden||choice.value||d.value||q.value){{choice.value=d.value=q.value='';apply()}}
  t.focus({{preventScroll:true}});t.scrollIntoView({{block:'center'}})
 }}else if(t===id('find')){{q.focus({{preventScroll:true}});t.scrollIntoView()}}
}}
document.querySelectorAll('a[data-quick]').forEach(link=>{{link.href="#find?show="+link.dataset.quick+(link.dataset.code?"&disease="+link.dataset.code:"");link.addEventListener('click',ev=>{{
 if(ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return
 ev.preventDefault()
 q.value='';choice.value=link.dataset.quick;d.value=link.dataset.code||'';apply()
 sync();go()
}})}})
window.addEventListener('hashchange',go)
matchMedia('(min-width:741px)').addEventListener('change',apply)
window.addEventListener('scroll',()=>{{id('return').hidden=window.scrollY<id('lookup').offsetTop+220}},{{passive:true}})
apply();go()</script>
</html>
"""
    (HERE / "index.html").write_text(html)


if __name__ == "__main__":
    run()
