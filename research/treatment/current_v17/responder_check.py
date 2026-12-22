"""Audit patient counts and endpoints separately from the trial-level prediction test."""

import argparse
import json
from pathlib import Path

from iteration_scope import local_imports, require_local

with local_imports():
    import responder_data as paired
    from outside_join import risks
    from outside_search import rows, save, stamp, write
    from responder_fetch import frozen, study
    from responder_screen import HERE, OUT
require_local(paired)
SIDES = ("left", "right")


def contrast(a, b, c, d):
    if not all(float(x) == int(x) for x in (a, b, c, d)):
        raise ValueError("People require integer counts")
    return risks(int(a), int(b), int(c), int(d))


def people(r, a=None, b=None, source="registry"):
    # Never deduce an integer count from a percent.
    if a is None:
        a, b = r["left_people"], r["right_people"]
    n, m = r["left_response_n"], r["right_response_n"]
    ans = {
        "trial": r["trial"],
        "active": r["left"],
        "comparison": r["right"],
        "visit": r["visit"],
        "source": source,
        "a": a,
        "n": n,
        "c": b,
        "m": m,
        "active_pct": r["left_pct"],
        "comparison_pct": r["right_pct"],
        "reported_gap": r["y"],
    }
    if a != "":
        ci = contrast(a, n, b, m)
        for p, x, y in [
            (r["left_pct"], float(a), float(n)),
            (r["right_pct"], float(b), float(m)),
        ]:
            if abs(100 * x / y - float(p)) > 0.050001:
                raise ValueError("Check precision or group order")
    else:
        ci = dict.fromkeys(("difference", "difference_lower", "difference_upper"), "")
    return {**ans, **ci}


def group(n, side, index, flow_index=None, event_index=None, folder=OUT):
    # Only the first period of the flow table. Keep extensions separate.
    if flow_index is None:
        flow_index = [index]
    if event_index is None:
        event_index = index
    flow = [r for r in rows(folder / "flow.csv") if r["trial"] == n]
    flow = [
        r
        for r in flow
        if r["period"] == flow[0]["period"] and int(r["arm"][2:]) in flow_index
    ]

    def census(measure):
        s = [r for r in flow if r["measure"] == measure]
        if len(s) != len(flow_index) or len({r["arm"] for r in s}) != len(s):
            raise ValueError(n)
        return sum(int(r["people"]) for r in s)

    (ev,) = [
        r
        for r in rows(folder / "events.csv")
        if r["trial"] == n
        and int(r["arm"][2:]) == event_index
        and r["measure"] == "serious"
    ]
    a, b, c = census("STARTED"), census("NOT COMPLETED"), census("COMPLETED")
    if b + c != a or a <= 0:
        raise ValueError("Check participant flow")
    return {
        side + "_started": a,
        side + "_did_not_finish": b,
        side + "_period": flow[0]["period"],
        side + "_flow_name": " + ".join(
            r["title"] for r in flow if r["measure"] == "STARTED"
        ),
        side + "_event_name": ev["title"],
        side + "_event_time": ev.get("period", ""),
        side + "_serious": int(ev["people"]),
        side + "_safety_n": int(ev["n"]),
    }


def pair_ledger(r, ai, bi, **kwargs):
    d = {k: r[k] for k in ["trial", "left", "right", "visit"]}
    for side, j in zip(SIDES, (ai, bi), strict=True):
        d.update(group(r["trial"], side, j, **kwargs.get(side, {})))
    for label, num, den in [
        ("event", "serious", "safety_n"),
        ("exit", "did_not_finish", "started"),
    ]:
        d.update(
            {
                label + "_" + k: v
                for k, v in contrast(
                    *(d[s + "_" + f] for s in SIDES for f in (num, den))
                ).items()
            }
        )
    return d


def more(m, r, i, category, line=1, stat=None):
    record = paired.observation(m, {**r, "x_row": str(line)}, "x")
    # Registry analyses can be for a different row or comparator. Select and verify each explicitly.
    fields = [
        "paramType",
        "paramValue",
        "ciPctValue",
        "ciLowerLimit",
        "ciUpperLimit",
        "pValue",
        "statisticalMethod",
        "groupDescription",
    ]
    a = {}
    if stat:
        a = m["analyses"][stat - 1]
        if set(a["groupIds"]) != {m["groups"][int(r[k])]["id"] for k in SIDES}:
            raise ValueError("Wrong arms")
    return {
        "trial": r["trial"],
        "endpoint": category,
        "index": i,
        "line": line,
        "analysis": stat or "",
        **record,
        **{f: a.get(f, "") for f in fields},
    }


def sets(folder):
    frozen(folder)
    by = {r["trial"]: r for r in paired.reviewed()}
    for r in paired.locked():
        n = r["trial"]
        z = study(folder, n)["resultsSection"]["outcomeMeasuresModule"][
            "outcomeMeasures"
        ]
        yield n, by[n], z, r


# Exact counts are independently reported for these two contrasts, despite the rounded registry percentages.
REPORT = "https://www.ncbi.nlm.nih.gov/books/NBK624199/table/tr8269868382087082_ch01_t15/?report=objectonly"
DUP = {"NCT03930732": (241, 203), "NCT04456673": (186, 167)}
FLIGHT = ("NCT01712516", "NCT01727141")
ENHANCE = ("NCT04535986", "NCT04542057")


def extract(folder):
    tab, ledger, clinical = [], [], []
    for n, spec, z, r in sets(folder):
        # Include single components to see whether a large difference survives active comparison.
        for k in [int(spec["right"]), *([1, 2] if n in FLIGHT else [])]:
            c = dict(spec, right=str(k))
            entry, _ = paired.read_trial(z, c)
            main = int(spec["right"]) == k
            if main and abs(float(r["y"]) - entry["y"]) > 1e-8:
                raise ValueError(n)
            source = people(entry, *DUP[n], REPORT) if n in DUP else people(entry)
            tab.append(dict(source, training_panel=main, mean_gap=entry["x"]))
            if n not in (*DUP, *FLIGHT, *ENHANCE):
                continue
            ledger.append(pair_ledger(entry, int(c["left"]), k))
            for axis in ["x", "y"]:
                i = int(c[axis + "_index"])
                clinical.append(
                    more(
                        z[i - 1],
                        c,
                        i,
                        "survey change" if axis == "x" else "survey responders",
                        int(c[axis + "_row"]),
                        1 if n in DUP else None,
                    )
                )
            if n in DUP:
                clinical.append(
                    more(
                        z[0],
                        c,
                        1,
                        "flare-ups per year, see text for BOREAS placebo discrepancy",
                        1,
                        1,
                    )
                )
            if n in ENHANCE:
                clinical.append(more(z[8], c, 9, "breathlessness score", 3))
    return {"counts": tab, "comparison": ledger, "outcomes": clinical}


FILES = ["counts", "comparison", "outcomes"]


def manifest():
    return {
        p.relative_to(HERE).as_posix(): stamp(p)
        for p in [
            Path(__file__),
            HERE / "outside_join.py",
            HERE / "responder_people.py",
            OUT / "inputs.json",
            OUT / "events.csv",
            OUT / "flow.csv",
            *[OUT / (k + ".csv") for k in FILES],
        ]
    }


def locked():
    paired.locked()

    if json.loads((OUT / "checks.json").read_text()) != manifest():
        raise ValueError("Check outcomes")
    return {k: rows(OUT / (k + ".csv")) for k in FILES}


def run(folder, check):
    if not folder:
        if not check:
            raise ValueError("Supply archive or use --check")
        locked()
        return
    result = extract(folder)
    if set(result) != set(FILES):
        raise ValueError("Incomplete patient checks")
    for k, v in result.items():
        save(OUT / (k + ".csv"), v, check)
    write(
        OUT / "checks.json",
        (json.dumps(manifest(), indent=2, sort_keys=True) + "\n").encode(),
        check,
    )
    locked()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
