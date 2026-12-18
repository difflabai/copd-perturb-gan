"""Render an offline scenario calculator and verify the published budget claims."""

import json

from common import HERE, REPO, load, publish

DEST = REPO / "docs" / "comparisons"
SOURCES = [
    "questions",
    "coverage",
    "plans",
    "bounds",
    "effects",
    "feasibility",
    "overlap",
    "picks",
]
GS = ["copd", "osteo", "alz"]
CLEAR = {0: 68, 1: 55, 2: 46, 3: 40}
PREFIX = "19 shared"
LABELS = ["disease", "version", "method", "reference"]


def selected(data):
    p = data["plans"]
    picks = p[
        (p.objectives == "combined")
        & (p.include_first == PREFIX)
        & p.selected
        & (p.limit == 1)
    ]
    q = data["questions"]
    tests = q[q.combined].copy()
    v = picks.merge(
        tests,
        on=["disease", "key", "family", "low", "high", "n", "warning", "name"],
        validate="1:1",
    )
    if (
        len(v) != 55
        or len(picks) != 55
        or not v.included.equals(v.shared)
        or not v.affected.eq(v.influence).all()
        or not v.growth.eq(v.under_peak).all()
        or len(tests) != 68
        or tests.key.nunique() != 66
        or tests.all_three.sum() != 18
        or tests.shared.sum() != 19
        or tests.earlier.sum() != 50
        or tests.matched.sum() != 60
        or len(tests[tests.earlier & tests.matched]) != 42
        or len(tests[tests.shared & tests.eight_methods]) != 17
        or tests.under_peak.sum() != 9
        or tests.warning.sum() != 5
        or tests.n.lt(3).sum() != 6
    ):
        raise ValueError("Mismatched measurement list")
    tests["in_55"] = tests.set_index(["disease", "key"]).index.isin(
        v.set_index(["disease", "key"]).index
    )
    tests["batch"] = tests.shared.map({True: "1 · Original 19", False: "2 · Next 36"})
    tests.loc[~tests.in_55, "batch"] = "3 · Last 13"
    tests["growth_status"] = tests.under_peak.map(
        {True: "Two readings in range", False: "Insufficient"}
    )
    tests.loc[tests.warning, "growth_status"] = "Warning"
    tests["purpose"] = "Compare fixed shortlists only"
    tests["results_required"] = 4
    return tests.sort_values(["batch", "disease", "name"], ignore_index=True)


def verify(data, tests):
    curve = data["coverage"]
    metric = curve[curve.objectives.eq("combined")]
    x = metric[(metric.include_first == "none") & metric.limit.le(3)]
    if x.groupby("limit").tests.sum().to_dict() != CLEAR:
        raise ValueError("Changed minimum counts")
    y = (
        metric[(metric.include_first == PREFIX) & metric.limit.eq(1)]
        .set_index("disease")
        .loc[GS]
    )
    if y[["tests", "additional", "exact"]].values.tolist() != [
        [11, 7, 18],
        [7, 3, 23],
        [37, 26, 8],
    ] or (
        y.growth.sum(),
        y.warnings.sum(),
        y.simple_widest.max(),
        y.widest.max(),
        y["sparse"].sum(),
    ) != (8, 4, 3, 1, 6):
        raise ValueError("Changed 55-test illustration")
    latest = data["feasibility"]
    check = latest[latest.comparators.eq("five and prior")]
    by_mode = check.pivot(index="disease", columns="scenario", values="best_possible")
    if by_mode.loc[GS, ["retain", "new readings", "with growth"]].values.tolist() != [
        [1, 1, 0],
        [0, 1, 0],
        [5, 5, 0],
    ]:
        raise ValueError("Changed simultaneous best case")
    if check[check.scenario.eq("retain")].set_index("disease").loc[
        GS, "maximum_extra_warnings"
    ].tolist() != [0, 1, 1]:
        raise ValueError("Growth flags changed")
    q = data["bounds"]
    if (
        len(q) != 84
        or q.width.eq(0).sum() != 3
        or q.after_old_19.max() != 13
        or q.after_old_50.max() != 8
        or not q.groupby("disease").size().eq(28).all()
        or len(tests[tests.in_55]) != 55
    ):
        raise ValueError("Different questions")
    return y


def calculator(data, tests):
    rows = data["bounds"]
    effects = data["effects"]
    output = {}
    for d in GS:
        t = tests[tests.disease.eq(d)].sort_values("name", ignore_index=True)
        lookup = {k: i for i, k in enumerate(t.key)}
        g = rows[rows.disease.eq(d)]
        results = []
        for _, r in g.iterrows():
            h = effects[effects.open & (effects[LABELS] == r[LABELS]).all(axis=1)]
            pos = [lookup[k] for k in h[h.direction == 1].key]
            neg = [lookup[k] for k in h[h.direction == -1].key]
            if (
                -len(neg) != r.minimum
                or len(pos) != r.maximum
                or len(set(pos + neg)) != r.width
            ):
                raise ValueError("Inconsistent open effect")
            results.append(
                {
                    "version": r.version,
                    "method": r.method,
                    "against": r.reference,
                    "plus": pos,
                    "minus": neg,
                }
            )
        choices = []
        for r in t.itertuples():
            if not r.direct_open or r.new != 4:
                raise ValueError("Fixed result in calculator")
            choices.append(
                {
                    "name": r.name[0].upper() + r.name[1:],
                    "key": r.key,
                    "growth": r.growth_status,
                    "low": str(r.low),
                    "high": str(r.high),
                    "n": r.n,
                    "stage": int(r.batch[0]),
                    "affects": r.influence,
                    "shared": r.shared,
                    "latest": r.matched,
                    "retest": bool(getattr(r, "retest", False)),
                    "pastLow": int(getattr(r, "low_plates", 0)),
                    "pastHigh": int(getattr(r, "high_plates", 0)),
                }
            )
        output[d] = {"tests": choices, "results": results}
    return json.dumps(
        output, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")


def reader_sheet(tests):
    """Make the first download small, with units and only decision-relevant fields."""
    fields = {
        "batch": "Group",
        "disease": "Study",
        "name": "Drug",
        "low": "Lower amount (µM)",
        "high": "Higher amount (µM)",
        "results_required": "Readings for a pass",
        "influence": "Comparisons affected",
        "growth_status": "Cell growth",
        "n": "Other cell lines",
        "original": "Original search",
        "response": "Corrected search",
        "matched": "Latest search",
        "key": "ChEMBL parent",
        "purpose": "Use",
    }
    out = tests[list(fields)].copy()
    out["disease"] = out.disease.map(
        {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s"}
    )
    for k in ["original", "response", "matched"]:
        out[k] = out[k].map({True: "Yes", False: "No"})
    for k in ["low", "high"]:
        out[k] = out[k].map(str)
    if out.isna().any().any():
        raise ValueError("Incomplete download")
    return out.rename(columns=fields)


def checked_repeat(data, original):
    a = data["questions"]
    t = a[a.combined].copy()
    c = data["coverage"]
    b = data["bounds"]
    i = data["decisions"]
    id_cols = [
        "disease",
        "key",
        "low",
        "high",
        "name",
        "n",
        "warning",
        "under_peak",
        "influence",
    ]
    j = t[t.original_plan].merge(original, on=id_cols, validate="1:1")
    keep = (
        c[c.limit.eq(1) & c.include_first.eq("55 planned")].set_index("disease").loc[GS]
    )
    best = (
        i[
            i.comparators.eq("five and prior")
            & i.rule.eq("require repeat")
            & ~i.require_growth
        ]
        .set_index("disease")
        .loc[GS]
    )
    again = t[t.retest]
    if (
        len(j) != 68
        or not j.in_55.equals(j.starts_in_55)
        or len(t) != 80
        or t.key.nunique() != 75
        or len(again) != 12
        or again.low_plates.sum() != 9
        or again.high_plates.sum() != 12
        or again.under_peak.sum() != 1
        or again.warning.any()
        or t.groupby("batch").size().to_list() != [19, 36, 11, 14]
        or len(b) != 84
        or not b.groupby("disease").size().eq(28).all()
        or b.could_change.gt(0).sum() != 42
        or b.largest_shift.max() != 4
        or keep[["tests", "additional", "exact", "before_exact"]].values.tolist()
        != [[18, 7, 19, 9], [11, 4, 20, 5], [37, 0, 8, 8]]
        or not c[c.limit.eq(1)].groupby("include_first").tests.sum().to_dict()
        == {"none": 66, "19 shared": 66, "55 planned": 66, "68 planned": 75}
        or best.best_common_gain.to_list() != [1, 0, 5]
        or best.extra_warnings.to_list() != [0, 1, 1]
    ):
        raise ValueError("Recheck repeat assumptions")
    t["batch"] = t.batch.map(
        {1: "1 · First 19", 2: "2 · Next 36", 3: "3 · Add 11", 4: "4 · Last 14"}
    )
    t["growth_status"] = t.under_peak.map(
        {True: "Two readings in range", False: "Insufficient"}
    )
    t.loc[t.warning, "growth_status"] = "Warning"
    t["purpose"] = t.retest.map(
        {
            False: "Compare fixed shortlists only",
            True: "Fresh test at both levels after single misses",
        }
    )
    t["results_required"] = 4
    return t.sort_values(["batch", "disease", "name"], ignore_index=True)


def repeat_sheet(tests):
    x = reader_sheet(tests)
    x.insert(
        3,
        "Test type",
        tests.retest.map({True: "Recheck single misses", False: "First test"}),
    )
    x.insert(7, "Old readings at lower amount", tests.low_plates)
    x.insert(8, "Old readings at higher amount", tests.high_plates)
    return x


def export(check):
    data = {name: load(HERE / "budget" / (name + ".csv")) for name in SOURCES}
    tests = selected(data)
    verify(data, tests)
    other = {
        key: load(HERE / "repeat_budget" / (key + ".csv"))
        for key in ("questions", "effects", "bounds", "coverage", "plans", "decisions")
    }
    repeat = checked_repeat(other, tests)
    html = (HERE / "scenario.html").read_text()
    template = (HERE / "report.html").read_text()
    base = template.split("<style>", 1)[1].split("</style>", 1)[0]
    parts = {
        "STYLE": base,
        "SCENARIO": calculator(data, tests),
        "REPEATS": calculator(other, repeat),
        "SCRIPT": (HERE / "scenario.js").read_text(),
    }
    for k, v in parts.items():
        token = "@@" + k + "@@"
        if html.count(token) != 1:
            raise ValueError("Missing scenario field")
        html = html.replace(token, v)
    publish(DEST / "plan.html", html, check)
    other["steps"] = repeat_sheet(repeat)
    for k, v in other.items():
        publish(DEST / ("repeat-" + k + ".csv"), v, check)
    data["steps"] = reader_sheet(tests)
    for k, v in data.items():
        publish(DEST / ("budget-" + k + ".csv"), v, check)
