"""How much does the lung signal depend on coding, cohort choice and missing terms?

Descriptive sensitivity after the two registered checks. No treatment or model grades.
"""

import argparse
import gzip
import hashlib
import json
from fractions import Fraction
from math import ceil
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from iteration_scope import local_imports, require_local

with local_imports():
    import additional_eval as ev
    from additional_eval import (
        HERE,
        MAIN,
        SECOND,
        P,
        Trial,
        data,
        prep,
        publish,
        read,
        stamp,
    )
require_local(ev, data, prep)
OUT = P / "lung"
HARM = "Diabetic ketoacidosis"
TERMS = [
    MAIN,
    SECOND,
    *data.FLARES,
    "Emphysema",
    "Bronchitis chronic",
    *data.ADVERSE,
    data.DEATHS,
    data.TOTAL,
]
OUTPUT = ["series.csv", "context.csv", "omit.csv", "hypothetical.csv", "missing.csv"]
STAGES = ["first", "additional", "combined"]


def panel(cache):
    first = data.original.frozen()
    new = data.frozen()
    primary = ev.combine(first, new)
    primary = primary[(primary.series == "sglt") & (primary.term == MAIN)].set_index(
        "trial", verify_integrity=True
    )
    prot = prep.earlier.frozen()[0]
    extra = prep.frozen()[0]
    sources = pd.concat(
        [read(p / "sources.csv") for p in [P, prep.earlier.P]]
    ).set_index("trial", verify_integrity=True)
    out = []
    for group, folder, df in (
        ("first", "events", prot[prot.group.eq("sglt")]),
        ("additional", "followup", extra[extra.series.eq("sglt")]),
    ):
        for r in df.itertuples():
            raw = gzip.decompress(
                (cache / folder / (r.trial + ".json.gz")).read_bytes()
            )
            if sources.at[r.trial, "sha256"] != hashlib.sha256(raw).hexdigest():
                raise ValueError("Wrong registry snapshot " + r.trial)
            record = json.loads(raw)
            if group == "first":
                e = data.original.check_meta(record, r)
                u = SimpleNamespace(
                    trial=r.trial,
                    previous=r.previous,
                    series=r.group,
                    left=r.drug,
                    right="placebo",
                    a=str(int(r.active[2:])),
                    b=str(int(r.control[2:])),
                    enrolled=r.enrolled,
                )
                if prep.ids(u.a) != [r.active] or prep.ids(u.b) != [r.control]:
                    raise ValueError("Unexpected arm")
            else:
                e = data.check_meta(record, r)
                u = r
            for term in TERMS:
                t = data.fractions(u, e, term)[0]
                if t["against"] != "placebo":
                    raise ValueError("Unexpected treatment")
                if term == MAIN:
                    s = primary.loc[r.trial]
                    if (
                        s.drug != t["drug"]
                        or s.status != t["status"]
                        or ev.row(s) != ev.row(SimpleNamespace(**t))
                    ):
                        raise ValueError("Main counts changed")
                flag = r.conditions.lower()
                out.append(
                    dict(
                        **t,
                        stage=group,
                        conditions=r.conditions,
                        heart_failure="heart failure" in flag,
                        type1="type 1" in flag,
                        has_copd_term=primary.at[r.trial, "status"] == "complete",
                    )
                )
    v = pd.DataFrame(out)
    if (
        set(v.trial) != set(primary.index)
        or len(v) != len(TERMS) * 48
        or v.duplicated(["trial", "term"]).any()
    ):
        raise ValueError("Incomplete coverage")
    return v


def weighted(rows):
    # Exact common-odds score at the null. Its sign is that of the risk difference
    # weighted by n*m/(n+m) in each trial. Do not compare crude pooled percentages.
    observed = sum((t.active - t.expected for t in rows), start=Fraction(0))
    w = sum((Fraction(t.n * t.m, t.n + t.m) for t in rows), start=Fraction(0))
    return observed, w


def describe(t):
    rows = [ev.row(r) for r in t.itertuples() if r.status == "complete"]
    diff, w = weighted(rows)
    fields = {"per_1000": 1000 * float(diff / w) if w else None, "score": float(diff)}
    if len(t) and t.term.iloc[0] in (data.TOTAL, data.DEATHS):
        # Descriptive alone. Different observation periods and ascertainment.
        return dict(
            **fields,
            listed=len(t),
            complete=len(rows),
            a=sum(r.active for r in rows),
            n=sum(r.n for r in rows),
            b=sum(r.control for r in rows),
            m=sum(r.m for r in rows),
        )
    s = ev.stats(t)
    if s["informative"] and np.sign(float(diff)) != s["direction"]:
        raise ValueError("Direction changed")
    n = s["favor"] + s["higher"]
    return dict(
        **fields,
        **{k: v for k, v in s.items() if k != "grade"},
        sign_p=binomtest(s["favor"], n).pvalue if n else None,
    )


def subsets(q):
    yield "all", q
    yield "exact term available", q[q.has_copd_term]
    yield "exact term unavailable", q[~q.has_copd_term]
    yield "type 1 listed", q[q.type1]
    yield "no type 1 listed", q[~q.type1]
    yield "heart failure listed", q[q.heart_failure]
    yield "no heart failure listed", q[~q.heart_failure]
    yield "empagliflozin", q[q.drug.eq("empagliflozin")]


def sensitivities(q):
    for name, t in q.groupby("drug"):
        yield "omit " + name, q[~q.trial.isin(t.trial)]
    yield "systematic", q[q.assessment.eq("SYSTEMATIC_ASSESSMENT")]
    yield "non-systematic", q[q.assessment.eq("NON_SYSTEMATIC_ASSESSMENT")]
    yield (
        "other than canagliflozin or sotagliflozin",
        q[~q.drug.isin(["canagliflozin", "sotagliflozin"])],
    )
    yield (
        "other than both earlier canagliflozin trials",
        q[~(q.drug.eq("canagliflozin") & q.stage.eq("first"))],
    )
    yield "no earlier project overlap", q[~q.previous]


def minimum(rows, possible):
    # Pure stress test. Suppose only treated people have hidden events, each
    # within a known total serious count and using that count's denominators.
    # Put them in decreasing order of effect on the score. No missing term is
    # filled in the observed panels. This ignores any unobserved trials.
    need = -weighted(rows)[0]
    if need <= 0:
        return 0
    n = 0
    for r in sorted(possible, key=lambda r: Fraction(r.m, r.n + r.m), reverse=True):
        impact = Fraction(r.m, r.n + r.m)
        add = min(r.active, ceil(need / impact))
        need -= add * impact
        n += add
        if need <= 0:
            return n
    return None


def scenarios(q):
    t = q[q.term.eq(MAIN)]
    totals = q[q.term.eq(data.TOTAL) & ~q.has_copd_term]
    if (
        set(totals.trial) != set(t[~t.status.eq("complete")].trial)
        or not totals.status.eq("complete").all()
    ):
        raise ValueError("Missing serious denominator")
    if totals.empty:
        return [], totals
    if not t.status.isin(["complete", "absent"]).all():
        raise ValueError("Only absent terms allowed")
    rows = [ev.row(r) for r in t[t.status.eq("complete")].itertuples()]
    missing = [ev.row(r) for r in totals.itertuples()]
    k = minimum(rows, missing)
    out = []
    for a, b in [(0, 1), (1, 0), (2, 0)]:
        if any(t.active < a or t.control < b for t in missing):
            raise ValueError("Impossible stress test")
        x = rows + [Trial(a, t.n, b, t.m) for t in missing]
        s = ev.conditional(x)
        out.append(
            dict(
                absent=len(missing),
                extra_treated_each=a,
                extra_control_each=b,
                extra_treated_total=a * len(missing),
                extra_control_total=b * len(missing),
                least_exclusive_treated_to_erase_direction=k,
                **s,
            )
        )
    return out, totals


def evaluate(v):
    context = []
    omit = []
    checks = []
    missing = None
    for stage in STAGES:
        x = v if stage == "combined" else v[v.stage.eq(stage)]
        for rule, sub in subsets(x):
            for term, t in sub.groupby("term"):
                context.append(dict(stage=stage, subset=rule, term=term, **describe(t)))
        for rule, t in sensitivities(x[x.term.eq(MAIN)]):
            omit.append(dict(stage=stage, subset=rule, **describe(t)))
        hyp, missing = scenarios(x)
        checks.extend(dict(stage=stage, **row) for row in hyp)
    return v, pd.DataFrame(context), pd.DataFrame(omit), pd.DataFrame(checks), missing


def run(cache, check):
    if ev.D != "copd":
        raise ValueError("Use only in COPD")
    v = panel(cache)
    results = evaluate(v)
    OUT.mkdir(exist_ok=True)
    for name, table in zip(OUTPUT, results, strict=True):
        publish(OUT / name, table, check)
    files = [
        data.LOCK,
        data.original.RECEIPT,
        HERE / "additional_eval.py",
        HERE / "metabolic_math.py",
        HERE / "air_reports.py",
        *[OUT / k for k in OUTPUT],
    ]
    publish(
        OUT / "check.json", {str(f.relative_to(HERE)): stamp(f) for f in files}, check
    )
    d = results[1]
    print(
        d[d.term.eq(MAIN) & d.subset.isin(["all", "no heart failure listed"])][
            ["stage", "subset", "complete", "estimate", "low", "high", "per_1000"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
