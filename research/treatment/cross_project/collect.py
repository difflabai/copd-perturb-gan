"""Collect the three reports. All inputs are versioned. No model is refit."""

import csv
import hashlib
import io
import os
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

from connect import prepare

PROJECTS = {
    "copd": ("copd-perturb-gan", "7ee1951ace7210718987970dd67ce691fe98443d"),
    "osteo": ("osteoporosis-perturb-gan", "1c08dc15efe6c0ff9c4aee3b05631a362736406c"),
    "alz": ("alz-perturb-gan", "90dae84b9632e0208c2cb79a94d5af4f6cb8f541"),
}
COLUMNS = [
    "pg_rank",
    "repeat_rank",
    "neighbors_rank",
    "state_rank",
    "generated_rank",
    "pc3_rank",
    "joint_rank",
    "assay_rank",
    "target_call",
    "lower_call",
    "early_call",
    "growth_10",
    "exposure",
]
HERE = Path(__file__).resolve().parent


LABELS = {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s"}


# The default path reads files by immutable commit. Set LOCAL_REPOS for offline replay
# from a directory of clones named like the corresponding GitHub repositories.
@lru_cache(None)
def content(slug, version, file):
    if root := os.environ.get("LOCAL_REPOS"):
        return subprocess.check_output(
            ["git", "-C", str(Path(root) / slug), "show", f"{version}:{file}"]
        )
    url = f"https://raw.githubusercontent.com/difflabai/{slug}/{version}/{file}"
    with urlopen(url, timeout=60) as response:
        return response.read()


def get(slug, version, file, sources):
    url = f"https://raw.githubusercontent.com/difflabai/{slug}/{version}/{file}"
    data = content(slug, version, file)
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
    sources.append(
        [slug, version, file, len(rows), hashlib.sha256(data).hexdigest(), url]
    )
    return rows


def by_key(rows):
    grouped = {row["key"]: row for row in rows}
    assert len(grouped) == len(rows)
    return grouped


def save(filename, rows):
    with (HERE / filename).open("w", newline="") as f:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run():
    prior = HERE / "sources.csv"
    if prior.is_file():
        with prior.open(newline="") as f:
            cached = [
                r
                for r in csv.DictReader(f)
                if (r["repository"], r["commit"]) in PROJECTS.values()
            ]

        def check(row):
            key = (row["repository"], row["commit"], row["file"])
            if hashlib.sha256(content(*key)).hexdigest() != row["csv_sha256"]:
                raise ValueError(f"Input changed {key}")

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(check, cached))
    union, review, sources, details, growth = {}, {}, [], [], []
    trials, checks, plans = [], [], []
    panels = {
        k: []
        for k in (
            "partial",
            "first-result",
            "order",
            "bounds",
            "other-exposures",
            "other-sources",
            "second-study",
            "pitavastatin-trials",
            "pitavastatin-events",
            "pitavastatin-identity",
            "pitavastatin-peaks",
            "pitavastatin-cells",
            "vorinostat-pairs",
            "vorinostat-lines",
        )
    }
    companion = {
        "gaps": "docs/gaps.csv",
        "next-pairs": "docs/next-pairs.csv",
        "repeat-plates": "docs/repeats.csv",
        "cell-results": "docs/cell-results.csv",
        "comparisons": "docs/comparisons.csv",
        "exams": "docs/exams.csv",
        "follow": "docs/follow.csv",
        "parent-blood": "docs/parent-blood.csv",
        "pair-limits": "docs/pair-limits.csv",
        "donors": "docs/donors.csv",
        "donor-models": "docs/donor-models.csv",
        "donor-plans": "research/treatment/donor_check/proposed.csv",
        "donor-coverage": "research/treatment/donor_check/coverage.csv",
        "donor-layout": "research/treatment/donor_check/layout.csv",
        "checked-groups": "docs/checked-groups.csv",
        "source-summary": "research/treatment/source_check/summary.csv",
        "other-peaks": "docs/other-peaks.csv",
        "human-coverage": "research/treatment/daily_function/medicines.csv",
        "trial-coverage": "research/treatment/other_trials/medicines.csv",
        "additional-trials": "research/treatment/other_trials/review.csv",
        "lab-coverage": "research/treatment/shared_tests/summary.csv",
        "paired-models": "research/treatment/plate_order/yield.csv",
        "verified-plans": "docs/blood-plans.csv",
        "new-trials": "docs/recovered-medicines.csv",
        "repeat-needs": "docs/plate-needs.csv",
        "different-levels": "research/treatment/what_changes/gaps.csv",
        "active-forms": "research/treatment/active_forms/medicines.csv",
        "other-reading": "research/treatment/cell_readouts/medicines.csv",
        "later-effects": "research/treatment/tracked_times/medicines.csv",
        "peak-results": "docs/peak-medicines.csv",
        "peak-groups": "docs/peak-readings.csv",
        "peak-levels": "docs/peak-levels.csv",
        "late-plans": "docs/clock-plans.csv",
        "list-counts": "research/treatment/active_parent/lists.csv",
        "fixed-pairs": "research/treatment/split_studies/lookup.csv",
        "borrow-inputs": "docs/borrow-cells.csv",
        "borrow-runs": "research/treatment/borrow_cells/methods.csv",
        "borrow-history": "research/treatment/borrow_cells/history_methods.csv",
        "borrow-other": "research/treatment/borrow_cells/history_drugs.csv",
        "borrow-differences": "research/treatment/borrow_cells/differences.csv",
        "borrow-plans": "research/treatment/borrow_cells/plans.csv",
        "patterns": "docs/three-patterns.csv",
        "images": "docs/image-counts.csv",
        "blood-updates": "research/treatment/parent_levels/updates.csv",
    }
    panels.update({k: [] for k in companion})
    panels["restored"] = []
    for name, (slug, version) in PROJECTS.items():

        def read(file, slug=slug, version=version):
            return get(slug, version, file, sources)

        panel = read("docs/medicines.csv")
        current = by_key(read("docs/decisions.csv"))
        enrolled = by_key(
            [
                r
                for r in read("research/treatment/extended/enrolled.csv")
                if r["group"] in {"original", "added"}
            ]
        )
        label = LABELS[name]

        def add(k, path, label=label, read=read):
            items = read(path)
            panels[k].extend({"disease": label, **r} for r in items)
            return items

        added = {k: add(k, v) for k, v in companion.items()}
        if name == "osteo":
            add("restored", "research/treatment/reframe/older_wells.csv")
            for report, src in [
                ("trials", "registry"),
                ("events", "serious"),
                ("identity", "identity"),
                ("peaks", "pitavastatin"),
                ("cells", "other_summary"),
            ]:
                add(
                    "pitavastatin-" + report,
                    "research/treatment/donor_check/" + src + ".csv",
                )
        if name == "alz":
            add("vorinostat-pairs", "research/treatment/donor_check/neuron_pairs.csv")
            add("vorinostat-lines", "research/treatment/donor_check/neurons.csv")
        assert current == by_key(read("research/treatment/parent_levels/current.csv"))
        coverage = by_key(added["human-coverage"])
        wider = by_key(added["trial-coverage"])
        studies = by_key(added["cell-results"])
        measurements = by_key(added["next-pairs"])
        repeat = by_key(added["repeat-plates"])
        gaps = by_key(added["gaps"])
        new_blood = by_key(added["blood-updates"])
        conditional = {r["key"] for r in added["other-peaks"] if r["some_pair"] == "1"}
        assert all(
            r["any_clear"] == r["wells_any_clear"] == "0" for r in added["other-peaks"]
        )
        assert current.keys() == coverage.keys() == wider.keys()
        assert gaps.keys() == {
            k for k, r in current.items() if r["result"] == "Too little data"
        }
        assert conditional <= gaps.keys()
        first = by_key(add("first-result", "docs/first-result.csv"))
        partial = by_key(add("partial", "docs/partial.csv"))
        second = (
            by_key(
                [
                    r
                    for r in add("second-study", "docs/second-study.csv")
                    if r["primary"] == "1"
                ]
            )
            if name == "copd"
            else {}
        )
        for n in ("order", "bounds"):
            add(n, f"research/treatment/first_result/{n}.csv")
        add("other-exposures", "research/treatment/other_exposures/review.csv")
        add("other-sources", "research/treatment/other_exposures/sources.csv")
        extra = by_key(read("docs/measurements.csv"))
        notes = by_key(read("research/treatment/clinical_overlap/notes.csv"))
        links = by_key(read("research/treatment/clinical_overlap/matched.csv"))
        blood = by_key(read("docs/estimates.csv"))
        evidence = read("docs/trials.csv")
        readings = read("research/treatment/common_levels/shared.csv")
        trials.extend(
            {"disease": LABELS[name], **e} for e in evidence if e["included"] == "1"
        )
        checks.extend({"disease": LABELS[name], **r} for r in blood.values())
        if plans:
            assert readings == plans
        else:
            plans = readings
        threeway = {
            r["key"] for r in readings if r["studies"] == "copd+osteo+alz" and r["low"]
        }
        assert len(threeway) == 7
        assert (notes.keys() | links.keys() | blood.keys()) <= current.keys()
        assert enrolled.keys() == current.keys()
        assert by_key(panel).keys() == {
            k for k, r in enrolled.items() if r["group"] == "original"
        }
        assert extra.keys() == first.keys() <= current.keys()
        assert partial.keys() | second.keys() <= current.keys()
        label = LABELS[name]
        for key, outcome in current.items():
            base = enrolled[key]
            assert outcome["name"] == base["name"]
            ref = {
                "Medicine": base["name"].capitalize(),
                "ID": key,
                "Listed": base["listing"],
            }
            merged = review.setdefault(
                key, {**ref, **{s: "Outside this search" for s in LABELS.values()}}
            )
            assert all(merged[k] == v for k, v in ref.items())
            link = f"https://difflabai.github.io/{slug}/#drug-{key}"
            flag = outcome["growth_for_follow_up"] == "1"
            assert flag == (key in extra)
            trial = links.get(key, {})
            count = int(trial.get("parallel_with_results", 0))
            alt = blood.get(key, {}).get("pair_at", "")
            note = notes.get(key, {}).get("summary", "")
            href = ""
            if count or note or alt in ("first", "second"):
                href = f"https://github.com/difflabai/{slug}/blob/{version}/research/treatment/clinical_overlap/LINKS.md#{key.lower()}"
            merged["Same levels in all three"] = "Yes" if key in threeway else "No"
            merged[label + " trials"] = count
            merged[label + " note"] = note
            merged[label + " pair with"] = alt
            merged[label + " evidence"] = href
            merged[label + " first"] = first.get(key, {}).get("first_uM", "")
            merged[label + " shortlisted"] = first.get(key, {}).get("early_lists", "")
            merged[label + " partial"] = partial.get(key, {}).get("current", "")
            merged[label + " second"] = second.get(key, {}).get("direct", "")
            merged[label + " missing readings"] = outcome["additional_gene_levels"]
            h = coverage[key]
            g = gaps.get(key, {})
            t = wider[key]
            nxt = measurements.get(key, {})
            cell = studies.get(key, {})
            assert h["name"] == t["name"] == outcome["name"]
            assert bool(nxt) == (h["two_levels"] == "1")
            assert bool(cell) == (h["cell_test"] == "1")
            assert (int(t["prior"]) + int(t["additional"]) > 0) == (
                h["trial_link"] == "1"
            )
            if g:
                assert g["gap"] == outcome["gap"]
            if nxt:
                assert (
                    g
                    and int(nxt["missing_gene_readings"]) == 2
                    and nxt["inchikey"] == base["inchikey"]
                )
            info = {
                "two_levels": h["two_levels"],
                "pair_low": nxt.get("low_uM", ""),
                "pair_high": nxt.get("high_uM", ""),
                "growth_study": nxt.get("growth_at_both", ""),
                "lowered": nxt.get("changed", ""),
                "prior_lists": nxt.get("top_tens", ""),
                "trial_link": h["trial_link"],
                "prior_ids": t["prior_ids"],
                "additional_ids": t["additional_ids"],
                "exam_with": h["comparisons"],
                "tracked_with": h["followed_with"],
                "survey": h["any_survey"],
                "human": int("1" in (h["any_survey"], h["trial_link"])),
                "cell_test": h["cell_test"],
                "cell_note": cell.get("note", ""),
                "cell_in_range": cell.get("in_range", ""),
                "repeat": repeat.get(key, {}).get("repeat_check", ""),
                "fixed_miss": g.get("higher_miss", ""),
                "conditional": int(key in conditional),
                "blood_update": int(key in new_blood),
                "particle_pick": int(
                    g.get("pg_first") == "1" or g.get("pg_repeat") == "1"
                ),
            }
            merged[label] = outcome["result"]
            merged[label + " reason"] = outcome["reason"]
            merged[label + " growth available"] = "Yes" if flag else "No"
            merged[label + " report"] = link
            details.append(
                {
                    "disease": label,
                    **outcome,
                    **info,
                    "listing": base["listing"],
                    "group": base["group"],
                    "structure": base["inchikey"],
                    "parallel_trials_with_results": count,
                    "trial_ids": trial.get("trials", ""),
                    "reviewed_here": trial.get("reviewed_here", ""),
                    "evidence_note": note,
                    "pair_with": alt,
                    "evidence_url": href,
                    "link": link,
                }
            )
            if flag:
                assert (
                    extra[key]["name"] == base["name"]
                    and outcome["result"] == "Too little data"
                )
                growth.append({"disease": label, **extra[key], "link": link})

        for entry in panel:
            key = entry["key"]
            ref = {k: entry[k] for k in ("key", "name", "listing")}
            drug = union.setdefault(key, {**ref, "panels": 0, "main_passes": 0})
            assert all(drug[k] == v for k, v in ref.items())
            drug["panels"] += 1
            drug["main_passes"] += int(entry["target_call"] == "pass")
            drug[name + "_link"] = f"https://difflabai.github.io/{slug}/#drug-{key}"
            for field in COLUMNS:
                drug[name + "_" + field] = entry[field]
    assert len(union) == 516
    assert sum(r["panels"] for r in union.values()) == 798
    assert sum(r["main_passes"] > 0 for r in union.values()) == 67
    assert {r["name"] for r in union.values() if r["main_passes"] > 1} == {
        "hydroxychloroquine",
        "crizotinib",
        "midostaurin",
    }
    fields = ["name", "key", "listing", "panels", "main_passes"]
    for name in PROJECTS:
        fields.extend(name + "_" + col for col in ["link", *COLUMNS])
    with (HERE / "medicines.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(union.values(), key=lambda r: r["name"].casefold()))

    assert len(review) == 593 and len(details) == 1051
    assert Counter(row["result"] for row in details) == {
        "Too little data": 710,
        "Fell short": 340,
        "Depends on the study": 1,
    }
    assert len(growth) == 99 and len({r["key"] for r in growth}) == 65
    assert sorted(
        (r["name"], r["disease"]) for r in growth if r["missing_gene_levels"] == "1"
    ) == [("bortezomib", "Osteoporosis"), ("secnidazole", "Osteoporosis")]
    assert sum(int(r["missing_gene_levels"]) for r in growth) == 196
    assert len(trials) == 161 and len({r["trial"] for r in trials}) == 138
    assert (
        sum(
            r["parallel_trials_with_results"] > 0 and r["result"] == "Too little data"
            for r in details
        )
        == 28
    )
    assert (
        len(checks) == 236
        and sum(r["pair_at"] in {"first", "second"} for r in checks) == 15
    )
    assert len(panels["partial"]) == 102
    assert sum(r["current"] == "fixed miss" for r in panels["partial"]) == 100
    assert (
        sum(
            r["lab"] == "Too little data" and r["direct"] == "0"
            for r in panels["second-study"]
        )
        == 6
    )
    assert len(panels["other-exposures"]) == 16
    limits = panels["pair-limits"]
    assert len(limits) == 1045
    assert Counter(r["question"] for r in limits) == {
        "completed": 341,
        "no positive lower estimate": 95,
        "no pair anywhere": 299,
        "higher peak might add pair": 310,
    }
    assert sum(r["at_half"] == "1" for r in limits) == 306
    assert sum(r["at_tenth"] == "1" for r in limits) == 200
    assert sum(r["two_plates"] == "1" for r in limits) == 255
    assert (
        sum(
            r["question"] == "higher peak might add pair"
            and float(r["factor_to_pair"]) <= 2
            for r in limits
        )
        == 34
    )
    assert Counter(
        r["result_in_groups"] for r in panels["source-summary"] if r["flagged"] == "1"
    ) == {
        "pair across studies": 15,
        "no pair in checked studies": 7,
        "depends on study or binding": 4,
    }
    extra = [
        r for r in panels["donors"] if r["primary"] == "True" and r["enough"] == "True"
    ]
    assert len(extra) == 86 and len({r["key"] for r in extra}) == 68
    assert len({(r["disease"], r["key"]) for r in extra}) == 81
    gaps_here = [r for r in extra if r["result"] == "Too little data"]
    assert len({(r["disease"], r["key"]) for r in gaps_here}) == 59
    assert (
        len({(r["disease"], r["key"]) for r in gaps_here if r["under_low"] == "True"})
        == 6
    )
    assert not any(r["both"] == "True" for r in panels["donor-plans"])
    assert not any(r["follow"] == "True" for r in extra)
    assert sum(r["above"] == "True" for r in panels["vorinostat-pairs"]) == 0
    assert len(panels["vorinostat-pairs"]) == 26
    assert sum(r["results"] == "True" for r in panels["pitavastatin-trials"]) == 31
    incomplete = [r for r in details if r["result"] == "Too little data"]
    assert Counter(r["gap"] for r in incomplete) == {
        "lower": 483,
        "single": 99,
        "close": 3,
        "blood": 97,
        "uncertain": 22,
        "material": 6,
    }
    for flag, total in {
        "two_levels": 64,
        "human": 107,
        "cell_test": 344,
        "survey": 33,
        "trial_link": 83,
        "fixed_miss": 100,
        "conditional": 15,
    }.items():
        assert sum(int(r[flag] or 0) for r in incomplete) == total, flag
    assert (
        sum(any(int(r[k]) for k in ("human", "cell_test")) for r in incomplete) == 385
    )
    assert sum(int(r["blood_update"]) for r in details) == 14
    assert sum(r["human"] and r["two_levels"] == "1" for r in incomplete) == 14
    assert all(len(panels[n]) == 68 for n in ["exams", "follow"])
    for key, n in (("exams", 26), ("follow", 23)):
        assert sum(r["decision"] == "comparable" for r in panels[key]) == n
    assert sum(int(r["follow"]) for r in panels["follow"]) == 0
    pairs = panels["next-pairs"]
    shared = Counter(r["key"] for r in pairs)
    assert (len(pairs), len(shared), sum(n > 1 for n in shared.values())) == (
        64,
        51,
        11,
    )
    assert len({(p["key"], p["low_uM"], p["high_uM"]) for p in pairs}) == 51
    assert sum(int(p["changed"]) for p in pairs) == 17
    for k, rows in panels.items():
        if k not in {"follow", "exams", "lab-coverage"}:
            assert all(set(r) == set(rows[0]) for r in rows), k
        save(k + ".csv", rows)
    from margin import plan
    from priorities import assess

    master = prepare(details, panels)
    summary, pending, results = assess(master, panels)
    save("compare.csv", master)
    save("comparisons-needed.csv", summary)
    save("remaining-drugs.csv", pending)
    margins, runs, tests = plan(pending, panels)
    save("margins.csv", margins)
    save("run-limits.csv", runs)
    save("fewest-tests.csv", tests)
    save("lab-results.csv", results)
    save("trials.csv", trials)
    save("estimates.csv", checks)
    save("matched-levels.csv", plans)
    fields = [
        "Medicine",
        *LABELS.values(),
        "ID",
        "Listed",
        "Same levels in all three",
    ] + [
        title + " " + field
        for field in (
            "reason",
            "growth available",
            "missing readings",
            "first",
            "shortlisted",
            "partial",
            "second",
            "trials",
            "note",
            "pair with",
            "evidence",
            "report",
        )
        for title in LABELS.values()
    ]
    save(
        "decisions.csv",
        [
            {field: row.get(field, "") for field in fields}
            for row in sorted(review.values(), key=lambda r: r["Medicine"].casefold())
        ],
    )
    save(
        "details.csv",
        sorted(details, key=lambda r: (r["name"].casefold(), r["disease"])),
    )
    save(
        "followup.csv",
        sorted(
            growth,
            key=lambda r: (
                int(r["missing_gene_levels"]),
                r["name"],
                r["disease"],
            ),
        ),
    )
    with (HERE / "sources.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["repository", "commit", "file", "rows", "csv_sha256", "url"])
        w.writerows(sources)


if __name__ == "__main__":
    run()
