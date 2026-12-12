"""Audit total and repeat exacerbations in the sponsor's October 2026 PILASTER report."""

import argparse
import hashlib
import re
import subprocess
import xml.etree.ElementTree as et
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

from visits import save

PDFHASH = "6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5"
PDFURL = "https://trialwatch.app/files/" + PDFHASH + "/raw"
XMLHASH = "56a1a907cc3a3d7286071dbaf0bdf2bc556aa9542e7f40074a59ce1cbe300f64"
XMLURL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC6688371.1/PMC6688371.1.xml"
ARM = ["1600", "3200", "placebo"]
COHORT = ["Main", "China", "Global"]
GRADES = ["moderate or severe", "severe"]


def get(cache, name, url, sha):
    f = cache / name
    if not f.exists():
        with urlopen(url, timeout=70) as stream:
            b = stream.read()
    else:
        b = f.read_bytes()
    if hashlib.sha256(b).hexdigest() != sha:
        raise ValueError(name + " has changed")
    if not f.exists():
        f.write_bytes(b)
    return f


def pdf(cache):
    f = get(cache, "trialwatch.pdf", PDFURL, PDFHASH)
    text = subprocess.check_output(["pdftotext", "-layout", str(f), "-"]).decode()
    pages = {
        i + 1: [" ".join(x.split()) for x in p.splitlines() if x.strip()]
        for i, p in enumerate(text.split("\f"))
        if p.strip()
    }
    if len(pages) != 108 or not all(
        k in " ".join(pages[2])
        for k in [
            "CLI-06001AA1-04",
            "NCT04636801",
            "2023-510175-60-00",
            "2020-003666-40",
        ]
    ):
        raise ValueError("Unexpected report")
    for i, lines in pages.items():
        if not any(f"Page {i} / 108" in t for t in lines):
            raise ValueError("Page " + str(i))
    return pages


def pk(cache):
    t = et.parse(get(cache, "PMC6688371.1.xml", XMLURL, XMLHASH)).findall(
        ".//table-wrap"
    )[1]
    rows = [
        [" ".join("".join(x.itertext()).split()) for x in r] for r in t.findall(".//tr")
    ]
    if any(k not in q for k, q in zip(["800", "1600"], rows[0][1:], strict=True)):
        raise ValueError("Dose labels")
    mass = 687.5
    out = []
    for i, arm in enumerate(ARM[:2], 1):
        for label, key in [
            ("sputum at 2 h", "Concentration at 2"),
            ("plasma peak", "Cmax,ss"),
        ]:
            (row,) = [r for r in rows if r[0].startswith(key)]
            if "pg/mL" not in row[0]:
                raise ValueError(row)
            a = re.match(r"([\d,]+) \(([\d.]+)\)", row[i])
            g = float(a.group(1).replace(",", ""))
            out.append(
                {
                    "daily_ug": arm,
                    "compartment": label,
                    "gm_pg_ml": g,
                    "cv_pct": float(a.group(2)),
                    "total_uM": g / (mass * 1000),
                }
            )
    return pd.DataFrame(out)


def one(group, pattern):
    matching = [v for v in group if re.match(pattern, v)]
    if len(matching) != 1:
        raise ValueError((pattern, matching))
    return matching[0]


def counts_in(line):
    vals = [int(x) for x in re.findall(r"(\d+) \(<?\d+(?:\.\d+)?\)", line)]
    if len(vals) != 3:
        raise ValueError(line)
    return vals


def section(pages, start, stop):
    return [s for i in range(start, stop + 1) for s in pages[i]]


def parse_count(pages, lo, hi, cohort, grade):
    rows = section(pages, lo, hi)
    begin = next(
        i
        for i, x in enumerate(rows)
        if x.lower().startswith(cohort.lower() + " cohort (itt set)")
    )
    sub = rows[begin:]
    stop = next(
        i + 1 for i, x in enumerate(sub) if x.startswith("Total follow-up time")
    )
    part = sub[:stop]
    arms = one(part, r"^\(CHF6001 1600")
    if "3200" not in arms or "Placebo" not in arms:
        raise ValueError(arms)
    yrs = [float(x) for x in re.findall(r"\d+\.\d+", part[-1])]
    if len(yrs) == 4 and yrs[-1] == yrs[-2]:
        yrs.pop()
    source = {
        "n": [int(x) for x in re.findall(r"N= *(\d+)", one(part, r"^N="))],
        "any_printed": counts_in(one(part, r"^Participants with ")),
        "once": counts_in(one(part, r"^1 exacerbation")),
        "twice": counts_in(one(part, r"^2 exacerbations")),
        "more": counts_in(one(part, r"^>2 ex")),
        "events": [int(x) for x in one(part, r"^n \d+ ").split()[1:]],
        "years": yrs,
    }
    return [
        dict(
            cohort=cohort,
            grade=grade,
            arm=a,
            pages=f"{lo}-{hi}",
            **{k: r[j] for k, r in source.items()},
        )
        for j, a in enumerate(ARM)
        if all(len(v) == 3 for v in source.values())
    ]


def arms(pages):
    tables = []
    for j, c in enumerate(COHORT):
        for grade, spans in zip(
            GRADES,
            [[(21, 22), (23, 24), (24, 25)], [(39, 40), (40, 41), (41, 42)]],
            strict=True,
        ):
            tables.extend(parse_count(pages, *spans[j], c, grade))
    t = pd.DataFrame(tables)
    if len(t) != 18 or t.duplicated(["cohort", "grade", "arm"]).any():
        raise ValueError("Arm mismatch")
    return t


def calculate(t):
    t = t.copy()
    t["any_from_groups"] = t.once + t.twice + t.more
    t["any_gap"] = t.any_printed - t.any_from_groups
    t["first"] = t.any_from_groups
    t["repeats"] = t.events - t["first"]
    t["min_events"] = t.once + 2 * t.twice + 3 * t.more
    if (
        (t.events < t.min_events).any()
        or (t["first"] > t.n).any()
        or (t.years <= 0).any()
    ):
        raise ValueError("Impossible counts")
    for k in ["first", "repeats", "events"]:
        t[k + "_per_100py"] = 100 * t[k] / t.years
    t["risk_pct"] = 100 * t["first"] / t.n
    return t


def reconcile(t, pages):
    a, b, c = [
        t[t.cohort == n].set_index(["grade", "arm"]).sort_index() for n in COHORT
    ]
    for k in ["n", "once", "twice", "more", "first", "repeats", "events", "years"]:
        np.testing.assert_allclose(a[k] + b[k], c[k], atol=0.011)
    mismatches = t[t.any_gap != 0]
    if len(mismatches) != 1 or (
        mismatches.cohort.iloc[0],
        mismatches.arm.iloc[0],
        mismatches.grade.iloc[0],
        mismatches.any_gap.iloc[0],
    ) != ("Global", "1600", GRADES[0], 5):
        raise ValueError("Unexpected discrepancy")
    for pg in (48, 54):
        printed = counts_in(one(pages[pg], r"^Participants with 452 "))
        np.testing.assert_array_equal(c.loc[GRADES[0], "first"].reindex(ARM), printed)
    return True


def comparisons(t):
    out = []
    for (cohort, grade), g in t.groupby(["cohort", "grade"], sort=False):
        q = g.set_index("arm")
        ctrl = q.loc["placebo"]
        for arm in ARM[:2]:
            a = q.loc[arm]
            vals = {
                "cohort": cohort,
                "grade": grade,
                "arm": arm,
                "risk_gap_pp": a.risk_pct - ctrl.risk_pct,
                "crude_rate_ratio": a.events * ctrl.years / (a.years * ctrl.events),
            }
            for field in ("first", "repeats", "events"):
                vals[field + "_gap"] = a[field] - ctrl[field]
                vals[field + "_gap_per100py"] = (
                    a[field + "_per_100py"] - ctrl[field + "_per_100py"]
                )
            np.testing.assert_allclose(
                vals["first_gap_per100py"] + vals["repeats_gap_per100py"],
                vals["events_gap_per100py"],
            )
            out.append(vals)
    return pd.DataFrame(out)


def safety(pages):
    rows = []
    for cohort, pg in zip(COHORT, [71, 82, 88], strict=True):
        r = one(
            pages[pg],
            r"^\d{2,3}/\d{3,4} \(\d+\.\d%\) \d{2,3}/\d{3,4} \(\d+\.\d%\) \d{2,3}/\d{3,4}",
        )
        vs = re.findall(r"(\d+)/(\d+) \(([\d.]+)%\)", r)
        for arm, (x, n, pct) in zip(ARM, vs, strict=True):
            assert abs(100 * int(x) / int(n) - float(pct)) < 0.051
            rows.append(
                {
                    "cohort": cohort,
                    "page": pg,
                    "arm": arm,
                    "serious": int(x),
                    "denominator": int(n),
                    "percent": float(pct),
                }
            )
    t = pd.DataFrame(rows)
    assert t[t.cohort == "Global"].denominator.sum() == 3490
    for k in ["serious", "denominator"]:
        a, b, c = [t[t.cohort == n].set_index("arm")[k] for n in COHORT]
        assert (a + b).equals(c)
    return t


def adjusted(pages):
    rows = []
    for cohort, grade, policy, pg in [
        ("Main", GRADES[0], "assigned", 23),
        ("China", GRADES[0], "assigned", 24),
        ("Global", GRADES[0], "assigned", 25),
        ("Main", GRADES[0], "on treatment", 27),
        ("Main", GRADES[1], "assigned", 40),
        ("Main", GRADES[1], "on treatment", 43),
    ]:
        texts = pages[pg]
        index = texts.index("Adjusted rate ratio versus placebo")
        s = texts[index + 1]
        found = re.findall(r"(\d\.\d+) \((\d\.\d+), (\d\.\d+)\)", s)
        ps = next(r for r in texts[index + 2 :] if r.startswith("p-value")).split()[1:3]
        for arm, (value, lower, upper), p in zip(ARM[:2], found, ps, strict=True):
            rows.append(
                {
                    "cohort": cohort,
                    "grade": grade,
                    "strategy": policy,
                    "scale": "rate ratio",
                    "page": pg,
                    "arm": arm,
                    "estimate": float(value),
                    "lower": float(lower),
                    "upper": float(upper),
                    "p": float(p),
                }
            )
    for grade, pg in zip(GRADES, (38, 56), strict=True):
        s = " ".join(pages[pg]).split("ALTERNATIVE ESTIMAND")[0]
        estimates = re.findall(r"Hazard ratio: (\d\.\d+)", s)
        lows = re.findall(r"95% lower limit: (\d\.\d+)", s)
        highs = re.findall(r"95% upper limit: (\d\.\d+)", s)
        ps = re.search(r"p-value (\d\.\d+) (\d\.\d+)", s).groups()
        for arm, v, lo, hi, p in zip(ARM[:2], estimates, lows, highs, ps, strict=True):
            rows.append(
                {
                    "cohort": "Main",
                    "grade": grade,
                    "strategy": "assigned",
                    "scale": "first event HR",
                    "page": pg,
                    "arm": arm,
                    "estimate": float(v),
                    "lower": float(lo),
                    "upper": float(hi),
                    "p": float(p),
                }
            )
    r = pd.DataFrame(rows)
    if not ((r.lower < r.estimate) & (r.estimate < r.upper) & r.p.between(0, 1)).all():
        raise ValueError("Interval mismatch")
    return r


def health(pages):
    # Transcribe the split-column, multiline limits. Check each value against its page.
    records = [
        (
            "SGRQ total change as assigned",
            "points",
            31,
            [(-0.63, -2.03, 0.76, 0.373), (-1.27, -2.66, 0.11, 0.072)],
        ),
        (
            "SGRQ total change on treatment",
            "points",
            34,
            [(-0.63, -2.03, 0.77, 0.378), (-1.45, -2.84, -0.06, 0.041)],
        ),
        (
            "SGRQ responder",
            "odds ratio",
            58,
            [(1.084, 0.903, 1.301, 0.387), (1.259, 1.049, 1.512, 0.013)],
        ),
        (
            "pre-dose FEV1 change",
            "L",
            59,
            [(0.016, -0.007, 0.039, 0.162), (0.011, -0.012, 0.033, 0.342)],
        ),
    ]
    rows = []
    for measure, units, pg, entries in records:
        s = " ".join(pages[pg])
        for arm, (v, lo, hi, p) in zip(ARM[:2], entries, strict=True):
            for val in (v, lo, hi, p):
                prec = 2 if units == "points" and val != p else 3
                if f"{abs(val):.{prec}f}" not in s:
                    raise ValueError((pg, val))
            rows.append(
                {
                    "page": pg,
                    "arm": arm,
                    "measure": measure,
                    "units": units,
                    "estimate": v,
                    "lower": lo,
                    "upper": hi,
                    "p": p,
                }
            )
    return pd.DataFrame(rows)


def wilson(events, n):
    if not 0 <= events <= n or n <= 0:
        raise ValueError("Bad denominator")
    p = events / n
    z = 1.959963984540054
    mean = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    se = np.sqrt(p * (1 - p) / n + z**2 / (4 * n * n)) / (1 + z**2 / n)
    return mean - z * se, mean + z * se


def difference(x, n, y, m):
    a, b = wilson(x, n)
    c, d = wilson(y, m)
    p, q = x / n, y / m
    return p - q, p - q - np.hypot(p - a, d - q), p - q + np.hypot(b - p, q - c)


def risks(pages, trial, harm):
    rows = []
    for cohort in COHORT:
        t = trial[(trial.cohort == cohort)]
        s = harm[harm.cohort == cohort].set_index("arm").loc[ARM]
        outcomes = {"serious event": s.serious.tolist()}
        if cohort == "Main":
            outcomes["discontinued treatment"] = list(
                map(int, one(pages[12], "Discontinued the Treatment ").split()[-3:])
            )
            outcomes["SGRQ response"] = counts_in(one(pages[57], r"445 \(44"))
        for grade in GRADES:
            sub = t[t.grade == grade].set_index("arm").loc[ARM]
            np.testing.assert_array_equal(sub.n, s.denominator)
            outcomes["at least one " + grade] = sub["first"].tolist()
            outcomes["at least two " + grade] = (sub.twice + sub.more).tolist()
        for event, values in outcomes.items():
            m = s.at["placebo", "denominator"]
            for j, arm in enumerate(ARM[:2]):
                n = s.at[arm, "denominator"]
                a, l, h = difference(values[j], n, values[-1], m)
                rows.append(
                    {
                        "cohort": cohort,
                        "arm": arm,
                        "measure": event,
                        "x": values[j],
                        "n": n,
                        "control_x": values[-1],
                        "control_n": m,
                        "gap_pp": a * 100,
                        "lower": l * 100,
                        "upper": h * 100,
                    }
                )
    return pd.DataFrame(rows)


def main(cache, write):
    cache.mkdir(exist_ok=True, parents=True)
    pages = pdf(cache)
    t = calculate(arms(pages))
    reconcile(t, pages)
    h = safety(pages)
    for label, df in [
        ("event_counts", t),
        ("rates", comparisons(t)),
        ("safety", h),
        ("risks", risks(pages, t, h)),
        ("effects", adjusted(pages)),
        ("other_outcomes", health(pages)),
        ("kinetics", pk(cache)),
    ]:
        save(label + ".csv", df, write)
        print(label, len(df))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.cache, args.write)
