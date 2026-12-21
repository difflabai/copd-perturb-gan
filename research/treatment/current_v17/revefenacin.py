"""Compare day-85 responders within trials before averaging. Missing status is not a response."""

import argparse
import json
from dataclasses import dataclass
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import beta, norm

from iteration_scope import local_imports, require_local

with local_imports():
    import revefenacin_inputs as inputs
    from revefenacin_inputs import (
        HERE,
        KEYS,
        LOCK,
        SECOND,
        P,
        publish,
        stamp,
    )
require_local(inputs)
FILES = [
    "differences.csv",
    "summaries.csv",
    "unknowns.csv",
    "limits.csv",
    "safety.csv",
    "sites.csv",
    "decision.json",
]
REPORT = P / "analysis.json"
THRESHOLD = 5.0
PLACEBO = "placebo"
LOW = "88"
HIGH = "175"
STUDIES = list(KEYS)
HH = "assessed"
REC = "documented"
Z = norm.ppf(0.975)


@dataclass(frozen=True)
class Arm:
    count: int
    n: int
    start: int

    def __post_init__(self):
        if (
            any(
                not isinstance(x, (int, np.integer)) or isinstance(x, bool)
                for x in [self.count, self.n, self.start]
            )
            or not 0 <= self.count <= self.n <= self.start
            or self.n < 1
        ):
            raise ValueError("Invalid counts")

    @property
    def p(self):
        return self.count / self.n

    @property
    def missing(self):
        return self.start - self.n

    def assumed(self, q):
        if not 0 <= q <= 1:
            raise ValueError("Probability outside range")
        return (self.count + self.missing * q) / self.start

    def documented(self):
        return Arm(self.count, self.start, self.start)

    @property
    def variance(self):
        return self.p * (1 - self.p) / self.n

    def exact(self, error):
        return (
            beta.ppf(error, self.count, self.n - self.count + 1)
            if self.count > 0
            else 0.0,
            beta.isf(error, self.count + 1, self.n - self.count)
            if self.count < self.n
            else 1.0,
        )

    def wilson(self):
        n = self.n
        a = self.p + Z**2 / (2 * n)
        b = Z * np.sqrt(self.variance + Z**2 / (4 * n * n))
        return (a - b) / (1 + Z**2 / n), (a + b) / (1 + Z**2 / n)


def newcombe(a, b):
    l1, u1 = a.wilson()
    l0, u0 = b.wilson()
    diff = a.p - b.p
    low = diff - np.hypot(a.p - l1, u0 - b.p)
    high = diff + np.hypot(u1 - a.p, b.p - l0)
    return {"difference": 100 * diff, "low": 100 * low, "high": 100 * high}


def summarize(items, equal=False):
    if not items:
        raise ValueError("No studies")
    w = np.array([1 if equal else a.start + b.start for a, b in items], float)
    w = w / w.sum()
    d = w @ [a.p - b.p for a, b in items]
    se = np.sqrt((w * w) @ [a.variance + b.variance for a, b in items])
    limits = []
    for a, b in items:
        # Four one-sided tails per study across two independent proportions.
        k = 0.05 / (4 * len(items))
        la, ha = a.exact(k)
        lb, hb = b.exact(k)
        limits.append((la - hb, ha - lb))
    cons = w @ np.array(limits)

    def impute(fun):
        return 100 * (
            w
            @ [
                a.assumed(x) - b.assumed(y)
                for a, b in items
                for x, y in [fun(a.p, b.p)]
            ]
        )

    def oppose(shift):
        return impute(lambda x, y: (max(x - shift, 0.0), min(y + shift, 1.0)))

    if not np.isclose(oppose(0), 100 * d):
        raise ValueError("Imputation mismatch")
    tipping = 0 if d <= 0 else np.nan if oppose(1) > 0 else brentq(oppose, 0.0, 1.0)

    def copy(z):
        return impute(lambda x, y: (z, z))

    same = [copy(v) for v in [0.0, 1.0]]
    sizes = np.array(
        [[a.start, b.start, a.n, b.n, a.count, b.count] for a, b in items]
    ).sum(0)
    return {
        "k": len(items),
        "started": sizes[:2].sum(),
        "assessed": sizes[2:4].sum(),
        "missing": sizes[:2].sum() - sizes[2:4].sum(),
        "estimate": 100 * d,
        "se": 100 * se,
        "low": 100 * (d - Z * se),
        "high": 100 * (d + Z * se),
        "conservative_low": 100 * cons[0],
        "conservative_high": 100 * cons[1],
        "worst": oppose(1.0),
        "best": impute(lambda x, y: (1.0, 0.0)),
        "same_low": min(same),
        "same_high": max(same),
        "oppose10": oppose(0.1),
        "erases_at": 100 * tipping,
    }, w


def row(data, key, dose):
    r = data.loc[(key, dose)]
    return Arm(int(r.responders), int(r.assessed), int(r.started))


def combinations_of(studies):
    for k in range(len(studies), 0, -1):
        yield from combinations(studies, k)


def summaries(t):
    data = t.set_index(["trial", "dose"], verify_integrity=True)
    summaries = []
    different = []
    details = []
    extra = []
    for ref in [PLACEBO, LOW]:
        trials = STUDIES if ref == PLACEBO else STUDIES[:2]
        for seq in combinations_of(trials):
            ids = " ".join(KEYS[k] for k in seq)
            use = (
                "all"
                if len(seq) == len(trials)
                else "individual"
                if len(seq) == 1
                else "omit " + KEYS[next(x for x in trials if x not in seq)]
            )
            base = [(row(data, k, HIGH), row(data, k, ref)) for k in seq]
            for outcome in [HH, REC]:
                pairs = (
                    base
                    if outcome == HH
                    else [(a.documented(), b.documented()) for a, b in base]
                )
                if len(seq) == 1:
                    a, b = pairs[0]
                    different.append(
                        dict(
                            against=ref,
                            study=ids,
                            outcome=outcome,
                            a=a.count,
                            n=a.n,
                            b=b.count,
                            m=b.n,
                            **newcombe(a, b),
                        )
                    )
                for weight in ["starters", "equal"] if len(pairs) > 1 else ["starters"]:
                    r, w = summarize(pairs, weight == "equal")
                    meta = {
                        "against": ref,
                        "studies": ids,
                        "subset": use,
                        "weight": weight,
                        "outcome": outcome,
                    }
                    for k in [
                        "missing",
                        "worst",
                        "best",
                        "same_low",
                        "same_high",
                        "oppose10",
                        "erases_at",
                    ]:
                        if outcome == REC:
                            del r[k]
                    if outcome == REC:
                        del r["assessed"]
                    summaries.append({**meta, **r})
                    if outcome != HH or weight != "starters":
                        continue
                    for trial, (a, b), frac in zip(seq, pairs, w, strict=True):
                        details.append(
                            dict(
                                **meta,
                                study=KEYS[trial],
                                fraction=frac,
                                missing_active=a.missing,
                                missing_reference=b.missing,
                            )
                        )
                    if use == "all":
                        da = sum(
                            y * a.count / a.start
                            for (a, b), y in zip(base, w, strict=True)
                        )
                        db = sum(
                            y * b.count / b.start
                            for (a, b), y in zip(base, w, strict=True)
                        )
                        ma = sum(
                            y * a.missing / a.start
                            for (a, b), y in zip(base, w, strict=True)
                        )
                        mb = sum(
                            y * b.missing / b.start
                            for (a, b), y in zip(base, w, strict=True)
                        )
                        for q in [0.0, 0.25, 0.5, 0.75, 1.0]:
                            rate = (da - db + ma * q) / mb if mb > 0 else np.nan
                            extra.append(
                                {
                                    "against": ref,
                                    "active_missing_respond_pct": 100 * q,
                                    "reference_missing_to_tie": 100 * rate,
                                    "possible": bool(0 <= rate <= 1),
                                }
                            )
    return tuple(pd.DataFrame(q) for q in (different, summaries, details, extra))


def safety(t):
    data = t.set_index(["trial", "dose"], verify_integrity=True)
    values = []
    for comp in [PLACEBO, LOW]:
        for trial in STUDIES if comp == PLACEBO else STUDIES[:2]:
            for event, n in [("serious", "serious_n"), ("deaths", "death_n")]:

                def get(dose, trial=trial, event=event, n=n):
                    x = data.loc[(trial, dose)]
                    return Arm(int(x[event]), int(x[n]), int(x[n]))

                a, b = get(HIGH), get(comp)
                values.append(
                    dict(
                        against=comp,
                        study=KEYS[trial],
                        event=event,
                        a=a.count,
                        n=a.n,
                        b=b.count,
                        m=b.n,
                        **newcombe(a, b),
                    )
                )
    return pd.DataFrame(values)


def disposition(t):
    # Extra check prompted by discrepancies between the registered and reviewed
    # totals. Table 17 includes the two omitted sites for *airflow*. It supplies
    # no questionnaire status at those sites. Never add an airflow response.
    out = []
    table = t.set_index(["trial", "dose"], verify_integrity=True)
    more = {PLACEBO: 221 - 208, LOW: 215 - 205, HIGH: 208 - 197}
    if sum(more.values()) != 34:
        raise ValueError("Wrong site count")
    for scenario in ["baseline only", "allow excluded sites", "allow both"]:
        subset = table.copy()
        if scenario != "allow excluded sites":
            subset["started"] = table.at_baseline
        if scenario != "baseline only":
            for dose, extra in more.items():
                subset.loc[(SECOND, dose), "started"] += extra
        for trials, name in [([SECOND], KEYS[SECOND]), (STUDIES, "all")]:
            pairs = [(row(subset, k, HIGH), row(subset, k, PLACEBO)) for k in trials]
            d, _ = summarize(pairs)
            out.append(
                dict(
                    scenario=scenario,
                    scope=name,
                    **{
                        k: d[k]
                        for k in [
                            "started",
                            "assessed",
                            "missing",
                            "estimate",
                            "worst",
                            "best",
                            "oppose10",
                            "erases_at",
                        ]
                    },
                )
            )
    return pd.DataFrame(out)


def assess(s):
    out = {}
    for ref in [PLACEBO, LOW]:
        v = s[(s.outcome == HH) & (s.weight == "starters") & (s.against == ref)]
        (main,) = v[v.subset == "all"].itertuples()
        tests = {
            "all_positive": bool((v[v.k == 1].estimate > 0).all()),
            "above_five": bool(main.estimate > THRESHOLD),
            "low_positive": bool(main.low > 0),
            "drop_one": bool((v[v.k == main.k - 1].estimate > 0).all()),
            "opposing_ten": bool(main.oppose10 > 0),
        }
        out[ref] = {
            "checks": tests,
            "encouraging": all(tests.values()),
            "lower_above_five": bool(main.low > THRESHOLD),
            "conservative_positive": bool(main.conservative_low > 0),
            "all_missing_positive": bool(main.worst > 0),
        }
    return out


def receipt():
    return {
        str(f.relative_to(HERE)): stamp(f)
        for f in [LOCK, HERE / "revefenacin.py", *[P / f for f in FILES]]
    }


def frozen():
    inputs.frozen()
    if json.loads(REPORT.read_text()) != receipt():
        raise ValueError("Analysis changed")
    return [
        pd.read_csv(P / f, dtype={"against": str, "study": str}) for f in FILES[:-1]
    ]


def run(check):
    t = inputs.frozen()
    a, b, c, d = summaries(t)
    e = safety(t)
    f = assess(b)
    for path, data in zip(FILES, [a, b, c, d, e, disposition(t), f], strict=True):
        publish(P / path, data, check)
    publish(REPORT, receipt(), check)
    frozen()
    print(
        b[(b.subset == "all") & (b.weight == "starters")]
        .round(3)
        .to_string(index=False)
    )
    print(f)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
