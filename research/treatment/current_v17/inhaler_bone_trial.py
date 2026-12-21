"""Compare treatment arms, keeping clinical rates, scans and harms in their original units."""

import argparse
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_panel as panel
    from inhaler_bone_panel import BD, FF, FP, HERE, P, publish, read, stamp
require_local(panel)
SOURCE = HERE / "inhaler_sources.json"
INFO = P / "evidence.json"
XT, K, FFH, FPH, E, I, T = [
    "02536508",
    "02497001",
    "01957150",
    "00355342",
    "02465567",
    "02164513",
    "00268216",
]
GROUPS = {XT: (0, 1), K: (0, 1), FFH: (1, 0), FPH: (1, 0), E: (0, 2), I: (0, 2)}
PREFIX = {
    XT: ("BGF MDI 320", "GFF MDI"),
    K: ("BGF MDI 320", "GFF MDI"),
    E: ("BGF MDI 320", "GFF MDI"),
    I: ("FF/UMEC/VI", "UMEC/VI"),
    FFH: ("Participants Administered FF/VI", "Participants Administered VI"),
    FPH: ("Fluticasone Propionate/Salmeterol", "Salmeterol"),
}
FILES = [
    "density",
    "rates",
    "safety",
    "reports",
    "bounds",
    "exposure",
    "people",
    "trials",
]


def order(s, group, code, arms=None):
    indices = GROUPS[s] if arms is None else arms
    by = {r["id"]: r["title"] for r in group}
    ids = tuple(f"{code}G{i:03d}" for i in indices)
    if len(by) != len(group) or any(
        not by[k].startswith(prefix) for k, prefix in zip(ids, PREFIX[s], strict=True)
    ):
        raise ValueError("Check steroid and comparator")
    return ids


def take(a, keys, k="value", cast=float):
    vals = {t["groupId"]: t[k] for t in a}
    if len(vals) != len(a):
        raise ValueError("Duplicated arms")
    return tuple(cast(vals[x]) for x in keys)


def measures(a, s):
    return a[s]["outcomeMeasuresModule"]["outcomeMeasures"]


def row(a, s, i, j, mark):
    t = measures(a, s)[i]
    if mark.lower() not in t["title"].lower():
        raise ValueError("Changed outcome")
    q = t["classes"][j]
    keys = order(s, t["groups"], "O")
    active, control = take(q["categories"][0]["measurements"], keys)
    x, y = take(q.get("denoms", t["denoms"])[0]["counts"], keys, cast=int)
    return active, control, x, y


def interval(q):
    if float(q["ciPctValue"]) != 95 or q["ciNumSides"] != "TWO_SIDED":
        raise ValueError("Wrong interval")
    v, b, h = [float(q[k]) for k in ("paramValue", "ciLowerLimit", "ciUpperLimit")]
    if not b < v < h:
        raise ValueError("Inverted interval")
    return v, b, h


def num(s):
    return float(s.replace("−", "-").replace(" ", ""))


def cells(tree):
    return [[words(k) for k in row] for row in tree.iter("tr")]


def words(t):
    return " ".join("".join(t.itertext()).split())


def hips(a, tables):
    t = cells(tables["6664772"][1])
    if (
        "BGF" not in t[0][1]
        or "GFF" not in t[0][3]
        or t[14][0] != "Total hip BMD"
        or "Week 52" not in t[17][0]
        or "GFF" not in t[21][0]
    ):
        raise ValueError("KRONOS table changed")
    rows = []
    for site, k, sub in [("hip", 14, "secondary"), ("spine", 0, "primary")]:

        def y(i, k=k):
            return t[k + i + int(k == 0)]

        lo, hi = map(num, y(9)[1][1:-1].split(","))
        left, right = [num(y(4)[j]) for j in (1, 3)]
        v = num(y(8)[1])
        if abs(left - right - v) > 0.011:
            raise ValueError("Check trial order")
        if site == "spine":
            np.testing.assert_allclose(
                row(a, XT, 0, 0, "spine")[:2], [left, right], atol=0.006
            )
        rows.append(
            {
                "trial": "NCT" + XT,
                "id": BD,
                "site": site,
                "role": sub,
                "measure": "adjusted change",
                "weeks": 52,
                "active": left,
                "control": right,
                "active_n": int(y(1)[1]),
                "control_n": int(y(1)[3]),
                "difference": v,
                "lower": lo,
                "upper": hi,
                "annual": v,
                "extra_slope": "",
                "slope_lower": "",
                "slope_upper": "",
                "source": "KRONOS extension Table 2",
            }
        )
    for s, i, site, role in [
        (FFH, 0, "hip", "primary"),
        (FFH, 5, "spine", "secondary"),
        (FPH, 1, "hip", "secondary"),
        (FPH, 0, "spine", "primary"),
    ]:
        m = measures(a, s)[i]
        if (
            m["type"].lower() != role
            or "156" not in m["timeFrame"]
            or len(m["analyses"]) != 1
        ):
            raise ValueError("Check BMD outcome")
        q = m["analyses"][0]
        if set(q["groupIds"]) != set(order(s, m["groups"], "O")):
            raise ValueError("Changed comparison")
        dx, lb, ub = interval(q)
        if s == FFH:
            x, y, n1, n2 = row(a, s, i, 0, site)
            if "per year" not in m["classes"][0]["title"] or abs(x - y - dx) > 0.011:
                raise ValueError("Check annual changes")
            # Overall slope is primary, unlike unadjusted 156-week values.
            method = "adjusted slope per year"
            main, lo, hi, annual = dx, lb, ub, dx
            extra = [""] * 3
        else:
            x, y, n1, n2 = row(a, s, i, -1, site)
            if (
                "slope" not in q["groupDescription"]
                or m["classes"][-1]["title"] != "Week 156"
                or m["paramType"] != "MEAN"
            ):
                raise ValueError("Review slope versus end value")
            main = x - y
            # No matched interval for the final-visit mean difference.
            lo, hi = "", ""
            method = "observed change at week 156"
            annual = main / 3
            extra = [dx, lb, ub]
        rows.append(
            {
                "trial": "NCT" + s,
                "id": FF if s == FFH else FP,
                "site": site,
                "role": role,
                "measure": method,
                "weeks": 156,
                "active": x,
                "control": y,
                "active_n": n1,
                "control_n": n2,
                "difference": main,
                "lower": lo,
                "upper": hi,
                "annual": annual,
                "extra_slope": extra[0],
                "slope_lower": extra[1],
                "slope_upper": extra[2],
                "source": "Registry outcome " + str(i + 1),
            }
        )
    return pd.DataFrame(rows)


def rates(a):
    rows = []
    for s, n, drug, study in [(E, 5, BD, "ETHOS"), (I, 6, FF, "IMPACT")]:
        for i, key in [(0, "moderate or severe"), (n, "severe")]:
            m = measures(a, s)[i]
            x, y, n1, n2 = row(a, s, i, 0, "severe")
            for left in [0, 1] if s == E else [0]:
                pair = ["OG00" + str(left), "OG002"]
                (q,) = [u for u in m["analyses"] if u["groupIds"] == pair]
                if left:
                    if "BGF MDI 160" not in m["groups"][left]["title"]:
                        raise ValueError("Incorrect strength")
                    x, y = take(m["classes"][0]["categories"][0]["measurements"], pair)
                    n1, n2 = take(m["denoms"][0]["counts"], pair, cast=int)
                if q["paramType"].lower() != "rate ratio":
                    raise ValueError("Rate required")
                value, l, h = interval(q)
                if abs(x - value * y) > 0.016:
                    raise ValueError("Rate ratio inconsistent with rounded rates")
                rows.append(
                    {
                        "trial": "NCT" + s,
                        "study": study,
                        "id": drug,
                        "steroid_mcg": (160 if left else 320) if s == E else 100,
                        "primary_choice": not left,
                        "endpoint": key,
                        "weeks": 52,
                        "active_rate": x,
                        "control_rate": y,
                        "active_n": n1,
                        "control_n": n2,
                        "ratio": value,
                        "lower": l,
                        "upper": h,
                        "fewer_per_100_years": (y - x) * 100,
                        "source": "Registry outcome " + str(i + 1),
                    }
                )
    # Table 2 of the public primary report. The registry does not post results.
    for key, x, y, z, l, h in [
        ("moderate or severe", 0.85, 0.97, 0.88, 0.81, 0.95),
        ("severe", 0.16, 0.16, 1.02, 0.87, 1.20),
    ]:
        rows.append(
            {
                "trial": "NCT" + T,
                "study": "TORCH",
                "id": FP,
                "steroid_mcg": 500,
                "primary_choice": True,
                "endpoint": key,
                "weeks": 156,
                "active_rate": x,
                "control_rate": y,
                "active_n": 1533,
                "control_n": 1521,
                "ratio": z,
                "lower": l,
                "upper": h,
                "fewer_per_100_years": 100 * (y - x),
                "source": "TORCH Table 2",
            }
        )
    return pd.DataFrame(rows)


def events(a):
    rows, terms = [], []
    for s in GROUPS:
        ae = a[s]["adverseEventsModule"]
        flow = a[s]["participantFlowModule"]
        ids = order(s, ae["eventGroups"], "E")
        fid = order(s, flow["groups"], "F")
        tracks = {
            p["type"]: p["achievements"] for p in flow["periods"][0]["milestones"]
        }
        arms = [(ids[0], fid[0], "add-on"), (ids[1], fid[1], "control")]
        if s == E:
            if "BGF MDI 160" not in ae["eventGroups"][1]["title"]:
                raise ValueError("Wrong strength")
            arms.append(("EG001", "FG001", "lower"))
        for key, gid, label in arms:
            (group,) = [q for q in ae["eventGroups"] if q["id"] == key]
            n = group["seriousNumAtRisk"]
            if n != group["deathsNumAtRisk"]:
                raise ValueError("Check denominator")

            def value(name, gid=gid, tracks=tracks):
                return take(tracks[name], [gid], "numSubjects", int)[0]

            if value("STARTED") != value("COMPLETED") + value("NOT COMPLETED"):
                raise ValueError("Check participant flow")
            counts = {}
            for item in ae["seriousEvents"]:
                k = item["term"]
                if "fractur" not in k.lower() and "pneumonia" not in k.lower():
                    continue
                (stat,) = [q for q in item["stats"] if q["groupId"] == key]
                if stat["numAtRisk"] != n or k in counts:
                    raise ValueError("Nonuniform reporting")
                counts[k] = stat["numAffected"]
                terms.append(
                    {
                        "trial": "NCT" + s,
                        "arm": label,
                        "term": k,
                        "affected": counts[k],
                        "n": n,
                    }
                )
            if "Pneumonia" not in counts:
                raise ValueError("Missing pneumonia report")
            rows.append(
                {
                    "trial": "NCT" + s,
                    "arm": label,
                    "title": group["title"],
                    "started": value("STARTED"),
                    "completed": value("COMPLETED"),
                    "not_completed": value("NOT COMPLETED"),
                    "stopped_treatment": value("Not Completed IP") if s == I else "",
                    "safety": n,
                    "any_serious": group["seriousNumAffected"],
                    "pneumonia_exact": counts["Pneumonia"],
                    "hip_fracture_exact": counts.get("Hip fracture", ""),
                    "deaths_safety": group["deathsNumAffected"],
                }
            )
    return pd.DataFrame(rows), pd.DataFrame(terms)


def limits(terms, safety):
    result = []
    for (trial, arm), t in terms.groupby(["trial", "arm"], sort=False):
        n = safety.loc[(safety.trial == trial) & (safety.arm == arm), "safety"].item()
        for name, pattern in [("fracture", "fractur"), ("pneumonia", "pneumonia")]:
            subset = t[t.term.str.contains(pattern, case=False)]
            if (
                not len(subset)
                or set(subset.n) != {n}
                or subset.affected.lt(0).any()
                or subset.affected.gt(n).any()
            ):
                raise ValueError("Missing reports")
            low = int(subset.affected.max())
            high = min(int(subset.affected.sum()), n)
            result.append(
                {
                    "trial": trial,
                    "arm": arm,
                    "serious": name,
                    "terms": len(subset),
                    "n": n,
                    "min_people": low,
                    "max_people": high,
                    "min_per_100": low * 100 / n,
                    "max_per_100": high * 100 / n,
                }
            )
    return pd.DataFrame(result)


def check_pdfs(cache, inputs):
    data = {}
    for k in inputs:
        if k.endswith(".pdf"):
            b = subprocess.run(
                ["pdftotext", "-layout", str(cache / k), "-"],
                check=True,
                capture_output=True,
            ).stdout.decode()
            data[k] = " ".join(b.replace("–", "-").replace("−", "-").split())
    # Numeric fragments identify the rows transcribed from the pinned PDFs.
    rows = {
        "torch-paper.pdf": [
            "1.13 0.97 0.93 0.85",
            "0.88 (0.81-0.95)",
            "1.02 (0.87-1.20)",
            "231 205 246 193",
            "0.932 (0.765-1.134)",
            "12.3 13.3 18.3",
            "5.1 5.1 5.4 6.3",
            "52/164 78/166 65/163 82/165",
            "-3.1 -1.7 -2.9 -3.2",
        ],
        "ethos-extra.pdf": [
            "(N = 2144) (N = 2124)",
            "Bone fracture 46 (2.1) 38 (1.8) 44 (2.1) 46 (2.2) 174 (2.0)",
            "Pneumonia 116 (5.4) 101 (4.8) 67 (3.2) 118 (5.5)",
        ],
        "ethos-paper.pdf": [
            "1.08 1.07 1.42 1.24",
            "1.00 (0.91-1.10)",
            "90 (4.2) 93 (49.1) 75 (3.5) 78 (41.3) 48 (2.3)",
        ],
        "propionate-report.pdf": [
            "55(59) 49 (53)",
            "119 127",
            "six subjects in the FSC group and three subjects in the SAL group",
            "-1.8 (0.57)",
            "-2.9 (0.46)",
        ],
        "impact-report.pdf": ["98 (2) 32.6 [121] 85 (2) 26.9 [93] 37 (2) 24.7 [42]"],
        "budesonide-label.pdf": ["631 (80%, N=75)"],
        "furoate-label.pdf": ["13.2 [11.2, 15.1]"],
        "propionate-label.pdf": ["53 pg/mL", "84 pg/mL"],
    }
    if set(data) != set(rows):
        raise ValueError("Missing document")
    for k, l in rows.items():
        for token in l:
            if token not in data[k]:
                raise ValueError((k, token))


def exposure():
    x = panel.frozen()
    w = x[x.form == "main"].groupby("molecule").weight.first()
    rows = []
    for k, amount, peak, source, setting in [
        (BD, 320, 631, "budesonide-label.pdf Table 6", "three ingredients, 24 weeks"),
        (
            FF,
            100,
            13.2,
            "furoate-label.pdf Table 5",
            "three ingredients, population model",
        ),
        (
            FP,
            250,
            53,
            "propionate-label.pdf lines 1073–1076",
            "single steroid at steady state",
        ),
        (
            FP,
            500,
            84,
            "propionate-label.pdf lines 1073–1076",
            "single steroid at steady state",
        ),
    ]:
        nm = peak / w[k]
        rows.append(
            {
                "id": k,
                "steroid_mcg": amount,
                "context": setting,
                "mean_peak_pg_ml": peak,
                "molar_mass": w[k],
                "peak_total_plasma_nm": nm,
                "ratio_1nm": 1 / nm,
                "ratio_1000nm": 1000 / nm,
                "source": source,
            }
        )
    return pd.DataFrame(rows)


def people(a, tables, txt):
    m = measures(a, E)[1]
    if m["paramType"] != "COUNT_OF_PARTICIPANTS":
        raise ValueError("Verify participant endpoint")
    value = m["classes"][0]["categories"][0]["measurements"]
    counts = take(value, ["OG000", "OG001", "OG002"], cast=int)
    if counts != (1026, 1013, 1056):
        raise ValueError("Verify the trial release")

    def add(s, arm, n, marker, count, source):
        return {
            "trial": "NCT" + s,
            "arm": arm,
            "measure": marker,
            "n": n,
            "people": count,
            "per_100": 100 * count / n,
            "source": source,
        }

    rows = []
    eth = cells(tables["7924571"][1])
    if not eth[6][0].startswith("Final retrieved") or [
        int(v.split()[0]) for v in eth[6][1:4]
    ] != [30, 44, 56]:
        raise ValueError("Mortality endpoint")
    for token in [
        "1,959 (47%)",
        "1,036 (50%)",
        "317 [8%]",
        "97 [5%]",
        "447 (11%)",
        "272 (13%)",
    ]:
        if token not in txt["8086537"]:
            raise ValueError("Check IMPACT report")
    for j, (label, n1, n2) in enumerate(
        [("add-on", 2137, 2144), ("lower", 2121, 2124), ("control", 2120, 2125)]
    ):
        rows.append(
            add(
                E,
                label,
                n1,
                "moderate or severe flare-up",
                counts[j],
                "Registry outcome 2",
            )
        )
        rows.append(
            add(
                E,
                label,
                n2,
                "confirmed pneumonia",
                [90, 75, 48][j],
                "ETHOS safety table",
            )
        )
        rows.append(
            add(E, label, n2, "bone fracture", [46, 38, 44][j], "ETHOS Table S10")
        )
        rows.append(
            add(
                E,
                label,
                n2,
                "reported pneumonia category",
                [116, 101, 67][j],
                "ETHOS Table S10",
            )
        )
        rows.append(
            add(
                E,
                label,
                n1,
                "death in final time-to-event analysis",
                [30, 44, 56][j],
                "PMC7924571 Table 2",
            )
        )
    for j, (label, n) in enumerate([("add-on", 4151), ("control", 2070)]):
        for key, counts in [
            ("moderate or severe flare-up", [1959, 1036]),
            ("severe flare-up", [447, 272]),
            ("reported pneumonia", [317, 97]),
        ]:
            rows.append(add(I, label, n, key, counts[j], "PMC8086537 Figures 1 and 2"))
        rows.append(
            add(
                I,
                label,
                n,
                "death, recovered follow-up",
                [98, 66][j],
                "https://academic.oup.com/ajrccm/article/201/12/1508/8496657",
            )
        )
        rows.append(
            add(
                I,
                label,
                n,
                "decreased bone density or associated fractures",
                [98, 37][j],
                "IMPACT report, adverse events of special interest",
            )
        )
    for label, n, flares, fract in [("add-on", 92, 49, 6), ("control", 94, 55, 3)]:
        rows.append(
            add(
                FPH,
                label,
                n,
                "moderate or severe flare-up",
                flares,
                "SCO40041 Table 23",
            )
        )
        rows.append(
            add(FPH, label, n, "fracture except teeth", fract, "SCO40041 Table 22")
        )
    for label, n, f in [("add-on", 141, 4), ("control", 142, 2)]:
        rows.append(
            add(FFH, label, n, "nontraumatic fracture", f, "PMC7798365 results")
        )
    for label, n, f in [("add-on", 1533, 193), ("control", 1521, 205)]:
        rows.append(add(T, label, n, "death", f, "TORCH Table 2"))
    return pd.DataFrame(rows)


def checked():
    rec = json.loads(INFO.read_bytes())
    if rec["hashes"] != hashes() or rec["sources"] != json.loads(SOURCE.read_bytes()):
        raise ValueError("Changed evidence")
    return {k: read(P / (k + ".csv")) for k in FILES}


def hashes():
    files = [P / (k + ".csv") for k in FILES] + [
        SOURCE,
        HERE / "inhaler_bone_trial.py",
        panel.PLAN,
        panel.PANEL,
    ]
    return {str(f.relative_to(HERE)): stamp(f) for f in files}


def run(cache, check):
    if cache is None:
        if not check:
            raise ValueError("Expected the public records")
        checked()
        return
    inputs = json.loads(SOURCE.read_text())
    if len(inputs) != 19 or any(
        stamp(cache / k) != v["sha256"] for k, v in inputs.items()
    ):
        raise ValueError("Resolve changed records")
    check_pdfs(cache, inputs)
    tables = {}
    txt = {}
    records = {}
    for k in inputs:
        if k.endswith(".xml"):
            t = ET.parse(cache / k)
            tables[k.split(".")[0]] = list(t.iter("table-wrap"))
            txt[k.split(".")[0]] = words(t.getroot())
        if k.startswith("NCT"):
            u = json.loads((cache / k).read_bytes())
            name = k[3:-5]
            if u["protocolSection"]["identificationModule"]["nctId"] != k[:-5] or u[
                "hasResults"
            ] != (name != T):
                raise ValueError("Unexpected registry report")
            records[name] = u
    a = {s: records[s]["resultsSection"] for s in GROUPS}
    if (
        "four fractures reported for four patients" not in txt["7798365"]
        or "three fractures for two patients" not in txt["7798365"]
    ):
        raise ValueError("Check nontraumatic fracture definition")
    safety, terms = events(a)
    meta = pd.DataFrame(
        [
            {
                "trial": "NCT" + s,
                "study": records[s]["protocolSection"]["identificationModule"][
                    "briefTitle"
                ],
                "posted": records[s]["hasResults"],
                "url": "https://clinicaltrials.gov/study/NCT" + s + "?tab=results",
                "access": inputs["NCT" + s + ".json"]["url"],
            }
            for s in [*GROUPS, T]
        ]
    )
    for f, data in zip(
        FILES,
        [
            hips(a, tables),
            rates(a),
            safety,
            terms,
            limits(terms, safety),
            exposure(),
            people(a, tables, txt),
            meta,
        ],
        strict=True,
    ):
        publish(P / (f + ".csv"), data, check)
    publish(INFO, {"sources": inputs, "hashes": hashes()}, check)
    checked()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
