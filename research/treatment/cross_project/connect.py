"""Join current evidence by disease and parent. Preserve the result of the original search."""

from collections import Counter, defaultdict


def prepare(records, panels):
    def key(x):
        return x["disease"], x.get("key", x.get("Drug ID"))

    def unique(n, cond=lambda x: True):
        rows = [r for r in panels[n] if cond(r)]
        data = {key(r): r for r in rows}
        assert len(rows) == len(data), n
        return data

    plans = unique("verified-plans")
    costs = unique("repeat-needs")
    peaks = unique("peak-results")
    groups = [r for r in panels["peak-groups"] if r["use"] == "group"]
    trials = unique("new-trials")
    forms = unique("active-forms")
    limits = unique("different-levels")
    time = unique("later-effects")
    extra = unique("other-reading")
    timing = unique("late-plans", lambda r: r["tolerance"] == "1.25")
    allkeys = {key(r) for r in records}
    incomplete = {key(r) for r in records if r["result"] == "Too little data"}
    assert len(allkeys) == len(records) == 1051
    assert allkeys == costs.keys() == forms.keys() == trials.keys()
    assert incomplete == peaks.keys() == limits.keys()
    assert (
        time.keys()
        == extra.keys()
        == allkeys - {k for k, x in limits.items() if x["condition"] == "check product"}
    )
    assert plans.keys() <= incomplete and len(plans) == 61
    assert {k for k, v in plans.items() if v["kept"] == "True"} == timing.keys()
    assert sum(k in plans for k in incomplete if limits[k]["top_tens"]) >= 10
    original = {key(r) for r in records if r["two_levels"] == "1"}
    assert (
        len(original) == 64
        and len(original - plans.keys()) == 5
        and len(plans.keys() - original) == 2
    )
    assert {k[1] for k in plans.keys() - original} == {
        r["key"]
        for r in plans.values()
        if r["name"] in ("docetaxel anhydrous", "tretinoin")
    }
    assert len(original & timing.keys()) == 31
    assert len(groups) == 419
    seen = defaultdict(list)
    for g in groups:
        p = tuple(g[x] for x in ("trial", "outcome", "block", "category", "arm"))
        seen[p].append(g)
    assert [
        len(seen),
        len({r["trial"] for r in groups}),
        len({r["key"] for r in groups}),
    ] == [235, 37, 12]
    assert all(
        len(
            {
                (x["key"], x["reported"], x["unit"], x["free_min"], x["free_max"])
                for x in v
            }
        )
        == 1
        for v in seen.values()
    )
    assert len({key(g) for g in groups}) == 20
    assert Counter(key(r) for r in groups) == Counter(
        {k: int(v["groups"]) for k, v in peaks.items()}
    )
    assert all(
        x["pairs"] == x["both_miss"] and x["still_miss"] == x["large_repeated_half"]
        for x in peaks.values()
    )
    assert sum(int(r["pairs"]) for r in peaks.values()) == 49
    assert sum(int(r["repeated"]) for r in peaks.values()) == 47
    assert sum(int(r["after"]) > 0 for r in trials.values()) == 144
    assert sum(int(r["including_domains"]) > 0 for r in trials.values()) == 167
    assert sum(int(r["main_hold"]) for r in forms.values()) == 4
    assert sum(int(r["local_all_pair"]) for r in extra.values()) == 332
    assert sum(r["floor_new_pair"] == "True" for r in time.values()) == 13
    assert sum(int(r["floor_pair"] == "True") for r in time.values()) == 429
    list_totals = [
        (r["disease"], int(r["tests"]), int(r["touched"]), int(r["fully_covered"]))
        for r in panels["list-counts"]
        if r["scope"] == "all" and r["policy"] == "any revised"
    ]
    assert list_totals == [
        ("COPD", 2, 146, 0),
        ("Osteoporosis", 2, 230, 0),
        ("Alzheimer’s", 6, 443, 0),
    ]
    supply = Counter(
        (k[1], r["new_low"], r["new_high"]) for k, r in plans.items() if k in timing
    )
    assert len(supply) == 26 and sorted(x for x in supply.values() if x > 1) == [
        2,
        2,
        2,
        2,
        3,
    ]
    output = []
    for r in records:
        k = key(r)
        name = r["name"]
        p = plans.get(k, {})
        x = peaks.get(k, {})
        cost = costs[k]
        t = trials[k]
        form = forms[k]
        need = limits.get(k, {})
        other = extra.get(k, {})
        later = time.get(k, {})
        nearby = timing.get(k, {})
        assert name == cost["Medicine"]
        assert r["result"] == cost["Original decision"] == t["lab"] == form["result"]
        assert all(
            v["name"] == name for v in [t, form, p, x, need, other, later, nearby] if v
        )
        picked = bool(need.get("top_tens"))
        held = bool(int(form["main_hold"]))
        covered = k in timing
        old = r["two_levels"] == "1"
        if held:
            assert form["all_miss"] == "1" and k not in incomplete
        if covered:
            assert int(nearby["comparisons"]) == int(p["comparisons"])
            assert all(
                float(nearby["proposed_" + d]) == float(p["new_" + d])
                for d in ["low", "high"]
            )
        status = p.get("after", "earlier studies disagree" if old else "")
        first_check = x.get("new", "") == "True"
        if first_check:
            assert int(r["conditional"]) == 0 and x["previous"] == "False"
        trial = int(t["after"]) > 0
        if r["trial_link"] == "1":
            assert trial
        targets = need.get("condition", "")
        flags = set()
        if k in incomplete:
            if picked:
                flags.add("listed")
            if trial:
                flags.add("trial_now")
            if trial or r["survey"] == "1":
                flags.add("people_now")
            if int(t["including_domains"]) > 0 and not trial:
                flags.add("trial_detail")
            if picked and targets not in (
                "need another level",
                "gene target missed",
                "growth warning",
                "check product",
            ):
                raise ValueError("review new shortlist")
            if targets in ("gene target missed", "growth warning"):
                flags.add("miss_any")
            if cost["Technical coverage"] == "Repeat existing levels":
                flags.add("repeat_only")
            if cost["New levels needed for coverage"] == "2":
                flags.add("need_two")
            if cost["New levels needed for coverage"] == "1":
                flags.add("need_one")
            if cost["Additional plate readings at minimum"] == "":
                flags.add("verify")
            if int(x["groups"]):
                flags.add("groups")
            if first_check:
                flags.add("fresh")
            if int(x["large_repeated_half"]):
                flags.add("stress")
            if other.get("local_all_pair") == "1":
                flags.add("two_readouts")
            if later.get("floor_pair") == "True":
                flags.add("time_pair")
        if later.get("floor_new_pair") == "True":
            flags.add("late")
        if held:
            flags.add("form")
        if covered:
            flags.add("fits")
            if p["support"] == "strict":
                flags.add("two_labs")
            if int(p["comparisons"]):
                flags.add("separate")
            if int(r["particle_pick"]) == 1:
                flags.add("pg_fit")
            if "people_now" in flags:
                flags.add("people_fit")
            if supply[k[1], p["new_low"], p["new_high"]] > 1:
                flags.add("shared")
            if nearby["paired"] == "True":
                flags.add("nearby")
        elif old:
            flags.add("put_aside")
        output.append(
            {
                "disease": r["disease"],
                "key": r["key"],
                "name": name,
                "decision": r["result"],
                "qualify": form["product"] if held else "",
                "missing": cost["Technical coverage"],
                "minimum": cost["Additional plate readings at minimum"],
                "all_levels": targets,
                "lists": need.get("top_tens", ""),
                "earlier": old,
                "plan": status,
                "support": p.get("support", "") if covered else "",
                "low": p.get("new_low", ""),
                "high": p.get("new_high", ""),
                "comparisons": p.get("comparisons", ""),
                "pg_comparisons": p.get("pg_comparisons", ""),
                "peak_groups": x.get("groups", ""),
                "with_two": x.get("pairs", ""),
                "new_check": first_check,
                "drug_studies": t["after_ids"],
                "additional_detail": "|".join(
                    sorted(
                        set(t["including_domains_ids"].split("|"))
                        - set(t["after_ids"].split("|"))
                    )
                ),
                "survey": r["survey"],
                "filters": " ".join(sorted(flags)),
                "link": r["link"],
            }
        )
    totals = Counter(t for r in output for t in r["filters"].split())
    assert sum(int(x["minimum"] or "0") for x in output if key(x) in incomplete) == 1950
    wanted = {
        "listed": 212,
        "trial_now": 104,
        "people_now": 126,
        "trial_detail": 15,
        "miss_any": 395,
        "repeat_only": 44,
        "need_two": 415,
        "need_one": 93,
        "verify": 158,
        "groups": 20,
        "fresh": 6,
        "stress": 2,
        "two_readouts": 217,
        "time_pair": 229,
        "late": 13,
        "form": 4,
        "fits": 32,
        "two_labs": 11,
        "separate": 10,
        "pg_fit": 2,
        "people_fit": 10,
        "shared": 11,
        "nearby": 6,
        "put_aside": 33,
    }
    assert totals == wanted, totals
    return output
