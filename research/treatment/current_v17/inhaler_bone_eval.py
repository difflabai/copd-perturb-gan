"""Grade the original three choices and separate person counts from recurrent events."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_trial as trial
    from inhaler_bone_trial import BD, FF, FP

    import inhaler_bone_rank as rank
    from inhaler_bone_rank import HERE, IDS, LOCK, MAIN, ROUND, P, publish, stamp
require_local(rank, trial, trial.panel, rank.inf)
OUT = ROUND / "outcomes.csv"
RESULT = P / "results.json"
FILES = ["grade", "sensitivity", "hip_cutpoints", "risks", "serious_range", "strength"]
BONE = trial.panel.D == "osteo"
HIP = {BD: trial.XT, FF: trial.FFH, FP: trial.FPH}
LUNG = {BD: trial.E, FF: trial.I, FP: trial.T}
from math import sqrt
from statistics import NormalDist


def wilson(a, n):
    if not (0 <= a <= n and n > 0):
        raise ValueError("Invalid count")
    p = a / n
    z = NormalDist().inv_cdf(0.975)
    mid = (a + z * z / 2) / (n + z * z)
    width = z * sqrt(n * p * (1 - p) + z * z / 4) / (n + z * z)
    return p, mid - width, mid + width


def diff(a, n, b, m):
    x, l, h = wilson(a, n)
    y, s, t = wilson(b, m)
    z = x - y
    return [
        100 * v
        for v in (
            z,
            z - sqrt((x - l) ** 2 + (t - y) ** 2),
            z + sqrt((x - h) ** 2 + (s - y) ** 2),
        )
    ]


def validate(t):
    h = t["density"]
    r = t["rates"]
    hip = h[h.site == "hip"]
    lung = r[r.primary_choice & (r.endpoint == "moderate or severe")]
    for g, expected in [(hip, HIP), (lung, LUNG)]:
        if g.id.duplicated().any() or g.set_index("id").trial.to_dict() != {
            k: "NCT" + v for k, v in expected.items()
        }:
            raise ValueError("Missing or incorrect trial")
    if (
        not (
            (lung.lower > 0) & (lung.upper > lung.ratio) & (lung.lower < lung.ratio)
        ).all()
        or not np.isfinite(hip.annual).all()
    ):
        raise ValueError("Missing estimate")
    for q in hip.itertuples():
        years = q.weeks / 52 if q.measure == "observed change at week 156" else 1
        np.testing.assert_allclose(q.annual * years, q.difference)
        if abs((q.active - q.control) - q.difference) > 0.011:
            raise ValueError("Check direction")
    return hip, lung


def grade(t, c):
    hip, lung = validate(t)
    if BONE:
        passed = {q.id: bool(q.annual <= -0.5) for q in hip.itertuples()}
    else:
        passed = {q.id: bool(q.ratio < 1 and q.upper < 1) for q in lung.itertuples()}
    outcomes = {k: "pass" if passed[k] else "fail" for k in IDS}
    truth = pd.DataFrame([{"id": k, "outcome": s} for k, s in outcomes.items()])
    choices = rank.picks(c)
    if choices != json.loads((ROUND / "picks.json").read_bytes()):
        raise ValueError("Changed choice")
    selected = choices[rank.NAMES[MAIN]][0]
    rows = []
    for method, (key,) in choices.items():
        rows.append(
            {
                "method": method,
                "id": key,
                "drug": IDS[key],
                "same_as_primary": key == selected,
                "outcome": outcomes[key],
                "hits": int(passed[key]),
                "expected_random": sum(passed.values()) / 3,
            }
        )
    if (
        c.duplicated(["nm", "label", "form", "method"]).any()
        or len(c) != len(rank.NAMES) * 12
    ):
        raise ValueError("Missing scenario")
    v = c.copy()
    v["matches_primary"] = v.molecule.eq(selected)
    v["outcome"] = v.molecule.map(outcomes)
    cuts = []
    # These extra thresholds describe the same three estimates. The rule stays at 0.50.
    for k in [0.25, 0.4, 0.45, 0.5, 0.55, 0.6, 0.75, 1.0]:
        for q in hip.itertuples():
            cuts.append(
                {
                    "id": q.id,
                    "trial": q.trial,
                    "annual": q.annual,
                    "threshold": k,
                    "primary_rule": k == 0.5,
                    "flag": q.annual <= -k,
                }
            )
    return truth, pd.DataFrame(rows), v, pd.DataFrame(cuts)


def risks(t):
    # Newcombe's independent-proportions interval (method 10) on aggregate counts.
    # Descriptive only. It cannot account for censoring, attrition or multiplicity.
    rows = []
    for (s, what), g in t["people"].groupby(["trial", "measure"], sort=False):
        h = g.set_index("arm", verify_integrity=True)
        if set(h.index) != (
            {"add-on", "lower", "control"}
            if s == "NCT" + trial.E
            else {"add-on", "control"}
        ):
            raise ValueError("Unexpected arm")
        pairs = [("add-on", "control")]
        if "lower" in h.index:
            pairs.extend([("lower", "control"), ("add-on", "lower")])
        for a, b in pairs:
            p, q = h.loc[a], h.loc[b]
            v, l, u = diff(p.people, p.n, q.people, q.n)
            rows.append(
                {
                    "trial": s,
                    "measure": what,
                    "left": a,
                    "right": b,
                    "left_count": p.people,
                    "left_n": p.n,
                    "right_count": q.people,
                    "right_n": q.n,
                    "left_per_100": p.per_100,
                    "right_per_100": q.per_100,
                    "difference_per_100": v,
                    "lower": l,
                    "upper": u,
                }
            )
    return pd.DataFrame(rows)


def serious(t):
    # People may appear under multiple terms within a single arm.
    out = []
    for (s, what), g in t["bounds"].groupby(["trial", "serious"], sort=False):
        h = g.set_index("arm", verify_integrity=True)
        q = h.loc["control"]
        for label in h.index.drop("control"):
            u = h.loc[label]
            out.append(
                {
                    "trial": s,
                    "category": what,
                    "left": label,
                    "right": "control",
                    "min_difference": u.min_per_100 - q.max_per_100,
                    "max_difference": u.max_per_100 - q.min_per_100,
                }
            )
    return pd.DataFrame(out)


def doses(t):
    g = t["rates"]
    e = g[
        (g.trial == "NCT" + trial.E) & (g.endpoint == "moderate or severe")
    ].set_index("steroid_mcg", verify_integrity=True)
    if sorted(e.index) != [160, 320] or e.control_rate.nunique() != 1:
        raise ValueError("Both strengths required")
    return pd.DataFrame(
        [
            {
                "trial": "NCT" + trial.E,
                "endpoint": "moderate or severe",
                "left_mcg": 320,
                "right_mcg": 160,
                "left_rate": e.at[320, "active_rate"],
                "right_rate": e.at[160, "active_rate"],
                "ratio": 1.00,
                "lower": 0.91,
                "upper": 1.10,
                "source": "ETHOS Table 2, model estimate",
            }
        ]
    )


def receipt():
    paths = [
        LOCK,
        trial.INFO,
        HERE / "inhaler_bone_eval.py",
        OUT,
        *[P / (k + ".csv") for k in FILES],
    ]
    return {str(p.relative_to(HERE.parents[1])): stamp(p) for p in paths}


def run(check):
    _, _, c = rank.frozen()
    t = trial.checked()
    truth, g, v, cuts = grade(t, c)
    publish(OUT, truth, check)
    for k, f in zip(FILES, [g, v, cuts, risks(t), serious(t), doses(t)], strict=True):
        publish(P / (k + ".csv"), f, check)
    publish(RESULT, receipt(), check)
    print(g[g.method.eq(rank.NAMES[MAIN])].to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(cli.parse_args().check)
