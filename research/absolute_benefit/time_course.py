"""Reconstruct time free from a first COPD exacerbation from publisher risk sets."""

import argparse
import hashlib
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent
SOURCE_SHA256 = "026cbe9b901adbbd1219c4ae9833033d097b75c2dceff6787873620af757d917"
ENDPOINTS = ("total", "moderate_severe", "severe")
MODIFIERS = (
    "breathlessness",
    "CAT",
    "GOLD",
    "maintenance_medication",
    "smoking",
    "prior_exacerbation",
)


def extract(path):
    from openpyxl import load_workbook

    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected publisher workbook")
    source = load_workbook(path, read_only=True, data_only=True)
    timelines = []
    for row in list(source["Supplementary Figure 2"].values)[2:]:
        for offset, endpoint in zip((0, 4, 8), ENDPOINTS, strict=True):
            day, active, control = row[offset : offset + 3]
            if (active is None) == (control is None) or int(day) != day or day < 0:
                raise ValueError("Unexpected time-to-event record")
            flag = active if control is None else control
            if flag not in (0, 1):
                raise ValueError("Invalid event code")
            timelines.append(
                (
                    endpoint,
                    "active" if control is None else "control",
                    int(day),
                    flag,
                    1 - flag,
                )
            )
    life = (
        pd.DataFrame(
            timelines, columns=["endpoint", "arm", "day", "events", "censored"]
        )
        .groupby(["endpoint", "arm", "day"], as_index=False)
        .sum()
    )
    life.to_csv(ROOT / "life_table.csv", index=False)
    raw = list(source["Figure 4"].values)
    subgroups = []
    for block, begin in enumerate(range(2, len(raw), 4)):
        group = raw[begin]
        modifier = "overall" if block == 0 else MODIFIERS[(block - 1) // 2]
        for j, endpoint in enumerate(ENDPOINTS):
            r = raw[begin + 1 + j]
            ratios = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", str(r[7]))]
            if len(ratios) != 3:
                raise ValueError("Invalid subgroup effect")
            subgroups.append(
                {
                    "modifier": modifier,
                    "stratum": group[0],
                    "endpoint": endpoint,
                    "active_n": int(group[2].split("=")[1]),
                    "control_n": int(group[5].split("=")[1]),
                    "active_count": int(r[1]),
                    "control_count": int(r[4]),
                    "ratio": ratios[0],
                    "lo": ratios[1],
                    "hi": ratios[2],
                }
            )
    pd.DataFrame(subgroups).to_csv(ROOT / "subgroup_inputs.csv", index=False)
    source.close()


def survival(frame, horizon):
    data = frame.sort_values("day")
    n = int(data.events.sum() + data.censored.sum())
    risk = n
    last = 0
    s = 1.0
    area = 0.0
    terms = []
    if data.day.max() < horizon:
        raise ValueError("No observed support at horizon")
    for r in data.itertuples():
        if r.day > horizon:
            break
        area += (r.day - last) * s
        if r.events:
            if r.events >= risk:
                raise ValueError("Greenwood tail is undefined")
            terms.append((r.events / (risk * (risk - r.events)), area))
            s *= 1 - r.events / risk
        risk -= r.events + r.censored
        last = r.day
    area += (horizon - last) * s
    return {
        "n": n,
        "at_risk_before_horizon": int(
            data.loc[data.day >= horizon, ["events", "censored"]].to_numpy().sum()
        ),
        "event_probability": 1 - s,
        "variance_risk": s * s * sum(h for h, _ in terms),
        "rmst_days": area,
        "variance_days": sum(h * (area - start) ** 2 for h, start in terms),
    }


def time_effects(life):
    curves = []
    contrasts = []
    z = norm.ppf(0.975)
    for endpoint, group in life.groupby("endpoint", sort=False):
        for horizon in (365, 730):
            arms = {
                arm: survival(frame, horizon) for arm, frame in group.groupby("arm")
            }
            a, c = arms["active"], arms["control"]
            if (a["n"], c["n"]) != (464, 460):
                raise ValueError("Unexpected analysis-set size")
            curves.extend(
                [
                    {"endpoint": endpoint, "horizon": horizon, "arm": arm, **stats}
                    for arm, stats in arms.items()
                ]
            )
            gain = a["rmst_days"] - c["rmst_days"]
            margin = z * np.sqrt(a["variance_days"] + c["variance_days"])
            rd = c["event_probability"] - a["event_probability"]
            erm = z * np.sqrt(a["variance_risk"] + c["variance_risk"])
            contrasts.append(
                {
                    "endpoint": endpoint,
                    "horizon": horizon,
                    "additional_event_free_days": gain,
                    "days_lower95": gain - margin,
                    "days_upper95": gain + margin,
                    "fewer_first_events_per100": rd * 100,
                    "risk_lower95": 100 * (rd - erm),
                    "risk_upper95": 100 * (rd + erm),
                }
            )
    return pd.DataFrame(curves), pd.DataFrame(contrasts)


def modifiers(data):
    rows = []
    overall = data[data.modifier.eq("overall")].set_index("endpoint")
    for (modifier, endpoint), group in data[~data.modifier.eq("overall")].groupby(
        ["modifier", "endpoint"]
    ):
        a, b = list(group.itertuples())
        if a.active_n + b.active_n != 464 or a.control_n + b.control_n != 460:
            raise ValueError("Subgroups must exhaust the analysis sample")
        log_ratio = np.log(a.ratio / b.ratio)
        se = np.hypot(np.log(a.hi / a.lo), np.log(b.hi / b.lo)) / (2 * norm.ppf(0.975))
        bounds = np.exp(log_ratio + np.array([-1, 1]) * norm.ppf(0.975) * se)
        total = overall.loc[endpoint]
        rows.append(
            {
                "modifier": modifier,
                "endpoint": endpoint,
                "first": a.stratum,
                "second": b.stratum,
                "first_rr": a.ratio,
                "second_rr": b.ratio,
                "ratio_of_rrs": np.exp(log_ratio),
                "lower95": bounds[0],
                "upper95": bounds[1],
                "p": 2 * norm.sf(abs(log_ratio) / se),
                "active_count_excess_vs_overall": a.active_count
                + b.active_count
                - total.active_count,
                "control_count_excess_vs_overall": a.control_count
                + b.control_count
                - total.control_count,
            }
        )
    result = pd.DataFrame(rows).sort_values("p", kind="stable")
    result["holm_p"] = np.minimum(
        1, np.maximum.accumulate(result.p.to_numpy() * np.arange(len(result), 0, -1))
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-workbook", type=Path)
    args = parser.parse_args()
    if args.from_workbook:
        extract(args.from_workbook)
    curves, contrasts = time_effects(pd.read_csv(ROOT / "life_table.csv"))
    comparisons = modifiers(pd.read_csv(ROOT / "subgroup_inputs.csv"))
    for frame, name in (
        (curves, "time_by_arm.csv"),
        (contrasts, "time_effects.csv"),
        (comparisons, "subgroup_comparisons.csv"),
    ):
        frame.to_csv(ROOT / name, index=False, float_format="%.12g")
