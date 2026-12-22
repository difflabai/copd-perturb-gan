"""Read the fixed treatment comparisons, preserving endpoint and denominator differences."""

import argparse
import math
from statistics import NormalDist

from iteration_scope import local_imports, require_local

with local_imports():
    import matched_evidence_fit as f
require_local(f)
D, P, s = f.D, f.P, f.s
Z = NormalDist().inv_cdf(0.975)
SOURCE = ["endpoints.csv", "safety.csv"] + (
    ["nebulizer.csv", "powder.csv", "powder_counts.csv", "attacks.csv", "followup.csv"]
    if D == "copd"
    else []
)


def counts(a, n):
    if any(type(t) is not int for t in (a, n)) or not 0 <= a <= n or n < 1:
        raise ValueError("Check counts")
    return a / n


def wilson(a, n):
    p = counts(a, n)
    term = Z * math.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2))
    return tuple((p + Z**2 / (2 * n) + d * term) / (1 + Z**2 / n) for d in (-1, 1))


def delta(a, n, b, m):
    p, q = counts(a, n), counts(b, m)
    x, y = wilson(a, n)
    u, v = wilson(b, m)
    return {
        "effect": 100 * (p - q),
        "low": 100 * (p - q - math.hypot(p - x, v - q)),
        "high": 100 * (p - q + math.hypot(y - p, q - u)),
    }


def bounds(a, n, b, m, N, M):
    counts(a, n)
    counts(b, m)
    if n > N or m > M:
        raise ValueError("Negative unobserved count")
    # Complete the two groups with all possible event assignments.
    return {
        "both_none": 100 * (a / N - b / M),
        "worst": 100 * (a / N - (b + M - m) / M),
        "best": 100 * ((a + N - n) / N - b / M),
    }


def read(file):
    if file not in SOURCE:
        raise ValueError("Unknown input")
    data = s.read(P / file)
    if not data or any(
        None in x or None in x.values() or not x["source"].startswith("https://")
        for x in data
    ):
        raise ValueError("Incomplete source")
    return data


def benefit(r):
    if D == "osteo":
        a, b, n, m, N, M = [
            int(r[k])
            for k in (
                "active",
                "control",
                "y_n",
                "y_m",
                "enrolled_active",
                "enrolled_control",
            )
        ]
        # More fractures under placebo mean a positive benefit.
        return dict(
            scale="fewer per 100",
            **delta(b, m, a, n),
            **bounds(b, m, a, n, M, N),
            target=math.log(b / (m - b)) - math.log(a / (n - a)),
            placebo=b / m,
            interval="Newcombe",
        )
    y = float(r["estimate"])
    how = "reported"
    if r["id"] == "Long":
        from scipy.stats import t as student

        n, m = int(r["y_n"]), int(r["y_m"])
        va, vb = 17.251**2 / n, 18.268**2 / m
        df = (va + vb) ** 2 / (va**2 / (n - 1) + vb**2 / (m - 1))
        width = float(student.ppf(0.975, df)) * math.sqrt(va + vb)
        lo, hi = y - width, y + width
        how = "Welch from arm SD"
    elif r["se"]:
        se = float(r["se"])
        how = "reported SE"
    elif r["low"] and r["high"]:
        lo, hi = float(r["low"]), float(r["high"])
    elif r["id"] == "GLOW7" and not r["low"] and not r["high"]:
        how = "unavailable"
        lo = hi = ""
    else:
        raise ValueError("Expected an interval")
    if how == "reported SE":
        if se <= 0:
            raise ValueError("Bad standard error")
        lo, hi = y - Z * se, y + Z * se
    if not math.isfinite(y) or lo != "" and not lo < y < hi:
        raise ValueError("Bad interval")
    return {
        "scale": "points",
        "effect": y,
        "low": lo,
        "high": hi,
        "interval": how,
        "target": y,
        "placebo": "",
    }


def observations():
    q = f.inputs()
    rows = read("endpoints.csv")
    if [r["id"] for r in rows] != q.id.tolist():
        raise ValueError("Outcome keys changed")
    out = []
    for r, u in zip(rows, q.itertuples(), strict=True):
        if not r["locator"] or not r["p"] or min(int(r["y_n"]), int(r["y_m"])) <= 0:
            raise ValueError("Missing record")
        if u.id != "HORIZON" and min(int(r["x_n"]), int(r["x_m"])) <= 0:
            raise ValueError("Missing input group sizes")
        out.append(
            dict(
                id=u.id,
                trial=u.trial,
                main=u.main,
                visit=u.visit,
                x=u.x,
                n=int(r["y_n"]),
                m=int(r["y_m"]),
                **benefit(r),
                p=r["p"],
            )
        )
    return out


def safety():
    out = []
    keys = set()
    for r in read("safety.csv"):
        n, m = int(r["n"]), int(r["m"])
        for kind, a, b in (
            (r["event"], r["active"], r["control"]),
            (r["total"], r["all_active"], r["all_control"]),
        ):
            if not kind:
                if a or b:
                    raise ValueError("Unlabeled outcome")
                continue
            key = r["id"], kind
            if key in keys:
                raise ValueError("Duplicate event rate")
            keys.add(key)
            if (
                a == b == ""
                and r["id"].startswith("GOLDEN3-")
                and kind.startswith("trial exit")
            ):
                rate = {"effect": "", "low": "", "high": ""}
            else:
                rate = delta(int(a), n, int(b), m)
            out.append(
                dict(
                    id=r["id"],
                    event=kind,
                    at=r["followup"],
                    active=a,
                    n=n,
                    control=b,
                    m=m,
                    **rate,
                    source=r["source"],
                )
            )
    if {k for k, _ in keys} != set(f.inputs().id):
        raise ValueError("Check safety data coverage")
    return out


def counts_for_powder(percent):
    # Added after trial selection. Keep the week-specific denominators separate from the FAS.
    rates = {(q["id"], q["weeks"]): q for q in percent}
    expected = {
        ("GLOW1", "26", "placebo"),
        *(
            (name, week, cmp)
            for name, week in (("SHINE", "26"), ("GLOW2", "52"))
            for cmp in ("placebo", "tiotropium")
        ),
    }
    seen = set()
    raw = {}
    out = []
    for r in read("powder_counts.csv"):
        id = r["id"], r["weeks"], r["comparator"]
        if id in seen or id not in expected:
            raise ValueError("Duplicate or unknown group")
        seen.add(id)
        a, n, b, m, V, W, N, M = map(
            int,
            (
                r[k]
                for k in (
                    "active",
                    "n",
                    "control",
                    "m",
                    "fas_active",
                    "fas_control",
                    "started_active",
                    "started_control",
                )
            ),
        )
        if (
            not n <= V <= N
            or not m <= W <= M
            or not 0 < float(r["lo"]) < float(r["odds"]) < float(r["hi"])
        ):
            raise ValueError("Inconsistent counts or odds")
        if raw.setdefault(id[:2], (a, n, V, N)) != (a, n, V, N):
            raise ValueError("Different active groups")
        if id[-1] == "placebo":
            q = rates[id[:2]]
            if (round(100 * a / n, 1), round(100 * b / m, 1), r["p"]) != (
                float(q["active_pct"]),
                float(q["control_pct"]),
                q["p"],
            ):
                raise ValueError("Incomplete percentage match")
        for name, T, U in (("fas", V, W), ("started", N, M)):
            out.append(
                dict(
                    id=id[0],
                    weeks=id[1],
                    comparator=id[2],
                    denominators=name,
                    active=a,
                    n=n,
                    control=b,
                    m=m,
                    N=T,
                    M=U,
                    **delta(a, n, b, m),
                    **bounds(a, n, b, m, T, U),
                )
            )
    if seen != expected:
        raise ValueError("Missing source for powder counts")
    return out


def completions(a, n, N, c):
    """Bounds for an analysed response and completion in the same starter."""
    counts(c, N)
    counts(a, n)
    if n > N:
        raise ValueError("Too many assessed")
    return max(0, a + c - N), min(a, c), min(a + N - n, c)


def followup():
    roster = {}
    for r in read("followup.csv"):
        key = (r["id"], r["weeks"], r["group"])
        if key in roster:
            raise ValueError("Repeated trial arm")
        z = {
            k: int(r[k])
            for k in ("n", "completed", "ae_exit", "death_exit", "serious", "safety")
        }
        N = z["n"]
        if z["completed"] + z["ae_exit"] + z["death_exit"] > N or z["safety"] > N:
            raise ValueError("Check the visit and previous exits")
        counts(z["serious"], z["safety"])
        roster[key] = z
    if len(roster) != 10:
        raise ValueError("Review coverage")

    def pair(q):
        k = (q["id"], q["weeks"])
        return roster[(*k, "drug")], roster[(*k, q["comparator"])]

    both = []
    for q in read("powder_counts.csv"):
        a, b = pair(q)
        N, M = a["n"], b["n"]
        if (N, M) != (int(q["started_active"]), int(q["started_control"])):
            raise ValueError("Mismatched starter population")
        i, j, J = completions(int(q["active"]), int(q["n"]), N, a["completed"])
        h, k, K = completions(int(q["control"]), int(q["m"]), M, b["completed"])
        both.append(
            {
                "id": q["id"],
                "weeks": q["weeks"],
                "comparator": q["comparator"],
                "min_recorded": 100 * (i / N - k / M),
                "max_recorded": 100 * (j / N - h / M),
                "min_any": 100 * (i / N - K / M),
                "max_any": 100 * (J / N - h / M),
            }
        )
    attacks = []
    risks = []
    seen = set()
    for q in read("attacks.csv"):
        key = {k: q[k] for k in ("id", "weeks", "comparator")}
        ident = tuple(key.values())
        if ident in seen:
            raise ValueError("Duplicate attack comparison")
        seen.add(ident)
        a, b = pair(q)
        for how in ("hr", "ratio"):
            x, l, h = (q[how + p] for p in ("", "_low", "_high"))
            if (
                not x
                and not l
                and not h
                and how == "hr"
                and ident == ("SHINE", "26", "tiotropium")
            ):
                continue
            if not 0 < float(q["p_" + how]) < 1 or not float(x) > 0:
                raise ValueError("Invalid ratio")
            if q["id"] == "GLOW7" and not (l or h):
                continue
            if not 0 < float(l) < float(x) < float(h):
                raise ValueError("Check report")
        if q["id"] != "GLOW7":
            u, v, n, m = (int(q[k]) for k in ("flare", "control_flare", "n", "m"))
            if n > a["n"] or m > b["n"]:
                raise ValueError("Check follow-up")
            # Positive means fewer with an attack. Follow-up may be censored.
            attacks.append({**key, **delta(v, m, u, n)})
        elif any(q[k] for k in ("flare", "control_flare", "n", "m")):
            raise ValueError("Unknown counts")
        for k in ("completed", "ae_exit", "death_exit", "serious"):
            n = "safety" if k == "serious" else "n"
            risks.append(dict(**key, event=k, **delta(a[k], a[n], b[k], b[n])))
    if seen != {tuple(r[k] for k in ("id", "weeks", "comparator")) for r in both} | {
        ("GLOW7", "26", "placebo")
    }:
        raise ValueError("Incomplete comparison")
    return {"joint": both, "flares": attacks, "tolerability": risks}


def inhalers():
    powder = []
    for r in read("powder.csv"):
        v, w = map(float, (r["active_pct"], r["control_pct"]))
        if not (0 <= v <= 100 and 0 <= w <= 100):
            raise ValueError("Bad percentages")
        powder.append(dict(**r, extra=round(v - w, 1)))
    if [(r["id"], r["weeks"]) for r in powder] != [
        ("GLOW1", "26"),
        ("GLOW2", "26"),
        ("GLOW7", "26"),
        ("SHINE", "26"),
        ("GLOW2", "52"),
    ]:
        raise ValueError("Visit overlap")
    nebs = []
    ctrl = {}
    sizes = {r["id"]: (int(r["y_n"]), int(r["y_m"])) for r in read("endpoints.csv")}
    for r in read("nebulizer.csv"):
        k = r["id"]
        trial = k.split("-")[0]
        a, n, b, m, N, M = [
            int(r[g])
            for g in ("active", "n", "control", "m", "itt_active", "itt_control")
        ]
        if sizes[k] != (N, M) or ctrl.setdefault(trial, (b, m, M)) != (b, m, M):
            raise ValueError("Mismatched nebulizer study")
        if not 0 < float(r["low"]) < float(r["odds"]) < float(r["high"]):
            raise ValueError("Check odds ratios")
        for scope in ("itt", "printed"):
            T, U = int(r[scope + "_active"]), int(r[scope + "_control"])
            nebs.append(
                dict(
                    id=k,
                    denominators=scope,
                    n=n,
                    m=m,
                    N=T,
                    M=U,
                    **delta(a, n, b, m),
                    **bounds(a, n, b, m, T, U),
                )
            )
    if len(nebs) != 8 or {r["id"] for r in nebs} != {
        k for k in sizes if k.startswith("GOLDEN")
    }:
        raise ValueError("Nebulizer coverage")
    return {
        "response": powder,
        "powder_missing": counts_for_powder(powder),
        "missing": nebs,
    }


def compute(check):
    out = {"observed": observations(), "events": safety()}
    if D == "copd":
        out.update(inhalers())
        out.update(followup())
    for name, rows in out.items():
        s.save(P / (name + ".csv"), rows, check)
    s.store_json(
        P / "observations.json",
        {
            key: s.digest(P / key)
            for key in ("inputs.csv", *SOURCE, *(name + ".csv" for name in out))
        },
        check,
    )
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    print({k: len(v) for k, v in compute(args.check).items()})
