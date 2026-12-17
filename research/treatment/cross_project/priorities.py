"""Fixed-list contrasts and later observations. No outcomes are imputed."""

import itertools
from collections import Counter, defaultdict

LABELS = ("COPD", "Osteoporosis", "Alzheimer’s")
PLUS = "With THP-1"
MINUS = "Without THP-1"
MAIN = "Original"
HI = "10 µM"
LOW = "Near 1 µM"
CHECK = "10 and near 1 µM"
PG = "ParticleGAN • "
CASES = (
    ("regression", PLUS, MINUS),
    *[
        (f"search_{seed}", PG + "with • " + str(seed), PG + "without • " + str(seed))
        for seed in (22, 251)
    ],
    *[
        (
            f"swap_{seed}",
            PG + "with • " + str(seed),
            "Measured swap • with • " + str(seed),
        )
        for seed in (22, 251)
    ],
)
FALL = "Fell short"
OPEN = "Too little data"
MIX = "Depends on the study"


def bounds(left, right, decision):
    a, b = set(left), set(right)
    if (
        len(left) != 10
        or len(right) != 10
        or len(a) != 10
        or len(b) != 10
        or not (a | b) <= decision.keys()
    ):
        raise ValueError("Incomplete list")
    if set(decision.values()) - {FALL, OPEN, MIX}:
        raise ValueError("New outcome type")
    pending = {k for k in a | b if decision[k] != FALL}
    x = (a - b) & pending
    y = (b - a) & pending
    return (
        {
            "shared": len(a & b),
            "shared_open": len(a & b & pending),
            "known_misses": len((a ^ b) - pending),
            "left_open": len(x),
            "right_open": len(y),
            "minimum": -len(y),
            "maximum": len(x),
        },
        x,
        y,
    )


def index(rows, cols=("disease", "key")):
    out = {tuple(r[c] for c in cols): r for r in rows}
    if len(out) != len(rows):
        raise ValueError("Duplicate study row")
    return out


def model_results(panels):
    table = index(panels["borrow-runs"], ("disease", "pool", "method"))
    history = index(panels["borrow-history"], ("disease", "pool", "method"))
    extra = index(panels["borrow-other"])
    exposures = index(panels["borrow-inputs"])
    assert len(extra) == 386 and len({k for d, k in extra}) == 273
    assert not {k for d, k in extra} & {k for d, k in exposures}
    assert (
        len(exposures) == 798
        and sum(int(v["used"]) > 0 for v in exposures.values()) == 528
    )
    out = []
    for d in LABELS:
        current = {k: v for (name, k), v in exposures.items() if d == name}
        for pool in (MAIN, HI, LOW, CHECK, "Other families"):

            def lookup(m, pool=pool, d=d):
                return (
                    history[d, "all", m]
                    if pool == "Other families"
                    else table[d, pool, m]
                )

            old, new = lookup(MINUS), lookup(PLUS)
            assert old["n"] == new["n"]
            row = {
                "disease": d,
                "pool": pool,
                "eligible": old["n"],
                "total_matches": old.get("hits_in_pool", old.get("signals")),
                "without": old["hits"],
                "with_lab": new["hits"],
                "availability": lookup("Availability only")["hits"],
                "scrambled": lookup("Scrambled THP-1")["hits"],
            }
            for seed in [22, 251]:
                for kind in ["with", "without"]:
                    row[f"particle_{kind}_{seed}"] = lookup(
                        f"ParticleGAN • {kind} • {seed}"
                    )["hits"]
                row["swap_" + str(seed)] = lookup(f"Measured swap • with • {seed}")[
                    "hits"
                ]
            out.append(row)
        assert len(current) == int(table[d, MAIN, PLUS]["n"])
        for name, field in [
            (MAIN, "signal"),
            (HI, "high_repeat"),
            (LOW, "low_repeat"),
            (CHECK, "pair_repeat"),
        ]:
            obs = {k: int(v[field]) for k, v in current.items() if v[field] != ""}
            assert len(obs) == int(table[d, name, PLUS]["n"])
            assert sum(obs.values()) == int(table[d, name, PLUS]["hits_in_pool"])
            for method in set(itertools.chain.from_iterable(k[1:] for k in CASES)):
                r = table[d, name, method]
                keys = r["drugs"].split("|")
                assert len(keys) == len(set(keys)) == 10 and sum(
                    obs[k] for k in keys
                ) == int(r["hits"])
                if name == MAIN and "rank_" + method in next(iter(current.values())):
                    assert [int(current[k]["rank_" + method]) for k in keys] == list(
                        range(1, 11)
                    )
    return out, table


def mark(r, *tags):
    f = set(r["filters"].split())
    r["filters"] = " ".join(sorted(f | set(tags)))


def enrich(master, panels):
    original = index(panels["borrow-inputs"])
    pictures = index(panels["images"])
    patterns = index(panels["patterns"])
    restored = index(panels["restored"])
    assert len(pictures) == 726 and len(patterns) == 755 and len(restored) == 143
    assert pictures.keys() <= master.keys() and patterns.keys() <= original.keys()
    assert restored.keys() <= master.keys() and not restored.keys() & original.keys()
    assert sum(r["close_repeated"] == "1" for r in pictures.values()) == 122
    assert sum(int(r["close_hits"]) for r in pictures.values()) == 0
    assert (
        sum(
            r["coverage"] == "Scored"
            and r["hit"] == "1"
            and r["blood"] == "Within lower estimate"
            for r in restored.values()
        )
        == 2
    )
    for pair, row in master.items():
        lab = original.get(pair, {})
        picture = pictures.get(pair, {})
        other = patterns.get(pair, {})
        new = restored.get(pair, {})
        if lab:
            assert (
                lab["name"] == row["name"] and row["decision"] == lab["prior_decision"]
            )
        if new:
            assert new["result"] == row["decision"] and new["name"] == row["name"]
        if picture.get("close_missing") == "1" and row["decision"] == OPEN:
            assert picture["incomplete"] == "True"
            mark(row, "extra_counts")
        if other.get("hit") == "True":
            mark(row, "three_patterns")
        if new.get("coverage") == "Scored":
            mark(row, "new_bone")
            if new["hit"] == "1":
                mark(row, "bone_match")
            if new["hit"] == "1" and new["blood"] == "Within lower estimate":
                mark(row, "bone_fit")
        if lab.get("signal") == "1":
            mark(row, "first_hit")
        if lab.get("high_repeat") == "1":
            mark(row, "repeat_hit")
        if lab.get("signal") == lab.get("high_repeat") == "1":
            mark(row, "confirmed_hit")
        if int(lab.get("used", "0")) > 0:
            mark(row, "extra_input")
        row.update(
            first_match=lab.get("signal", ""),
            repeat_match=lab.get("high_repeat", ""),
            both_levels_repeat=lab.get("pair_repeat", ""),
            growth_at_high=lab.get("growth_10", ""),
            extra_profiles_used=lab.get("used", ""),
            rank_without=lab.get("rank_Without THP-1", ""),
            rank_with=lab.get("rank_With THP-1", ""),
            separate_bone_test=new.get("coverage", ""),
            bone_match=new.get("hit", ""),
            bone_level_check=new.get("blood", ""),
            image_pair=picture.get("close_pair", ""),
            image_missing=picture.get("close_missing", ""),
            stronger_than_other_patterns=other.get("hit", ""),
            affected_lists="",
        )
    return master


def assess(records, panels):
    master = enrich(index(records), panels)
    results, models = model_results(panels)
    focus = defaultdict(list)
    tests = []
    for d in LABELS:
        g = {k: r for (name, k), r in master.items() if name == d}
        dec = {k: v["decision"] for k, v in g.items()}
        roster = {k for k, v in g.items() if "fits" in v["filters"].split()}
        assert roster == {v["key"] for v in panels["borrow-plans"] if v["disease"] == d}
        for label, m, n in CASES:
            x, y = [models[d, MAIN, method]["drugs"].split("|") for method in [m, n]]
            meta, a, b = bounds(x, y, dec)
            for k in sorted(a | b):
                focus[d, k].append((label, "first" if k in a else "second"))
            detail = dict(
                disease=d,
                comparison=label,
                first=m,
                second=n,
                **meta,
                open_drugs=len(a | b),
                usable_plans=len((a | b) & roster),
                left_outstanding="|".join(g[k]["name"] for k in sorted(a)),
                right_outstanding="|".join(g[k]["name"] for k in sorted(b)),
            )
            tests.append(detail)
    pending = []
    for pair, items in sorted(focus.items()):
        r = master[pair]
        r["affected_lists"] = "|".join(f"{k}={side}" for k, side in items)
        mark(r, "deciding")
        if "fits" in r["filters"].split():
            mark(r, "deciding_plan")
        if any(k.startswith("swap_") for k, _ in items):
            mark(r, "swap_gap")
        if any(k.startswith("regression") for k, _ in items):
            mark(r, "regression_gap")
        if any(k.startswith("search_") for k, _ in items):
            mark(r, "search_gap")
        pending.append(
            {
                key: r[key]
                for key in [
                    "disease",
                    "key",
                    "name",
                    "decision",
                    "affected_lists",
                    "missing",
                    "minimum",
                    "support",
                    "low",
                    "high",
                    "link",
                ]
            }
        )
    counts = Counter(k for r in records for k in r["filters"].split())
    assert len(records) == 1051 and len(tests) == 15 and len(pending) == 46
    assert Counter(r["decision"] for r in pending) == {OPEN: 45, MIX: 1}
    assert [
        counts[k]
        for k in (
            "three_patterns",
            "extra_counts",
            "new_bone",
            "bone_match",
            "bone_fit",
            "extra_input",
            "first_hit",
            "repeat_hit",
            "confirmed_hit",
            "deciding_plan",
            "swap_gap",
        )
    ] == [18, 14, 100, 9, 2, 528, 70, 17, 12, 6, 2]
    assert sum(int(r["minimum"] or "0") for r in pending) == 136
    assert sum(r["minimum"] not in ("", "0") for r in pending) == 37
    assert Counter(
        (r["first_match"], r["repeat_match"])
        for r in records
        if r["first_match"] == "1"
    ) == {("1", "1"): 12, ("1", "0"): 55, ("1", ""): 3}
    assert {r["name"] for r in records if r["both_levels_repeat"] == "1"} == {
        "colchicine",
        "pralatrexate",
    }
    assert {r["name"] for r in records if "bone_fit" in r["filters"].split()} == {
        "linezolid",
        "probenecid",
    }
    assert {
        tuple(r[k] for k in ("name", "disease"))
        for r in records
        if "swap_gap" in r["filters"].split()
    } == {("nilotinib", "Alzheimer’s"), ("duloxetine", "Alzheimer’s")}
    assert Counter(r["disease"] for r in pending) == dict(zip(LABELS, (6, 18, 22)))
    assert sum(r["shared"] == 10 for r in tests) == 6
    assert not any(0 < r["open_drugs"] <= r["usable_plans"] for r in tests)
    return tests, pending, results
