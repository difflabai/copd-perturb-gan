"""Translate the earlier relative effect to later absolute event burden."""

import json
from math import exp, isclose
from pathlib import Path

import pandas as pd

from effect import effect

ROOT = Path(__file__).resolve().parent


def rates(row):
    if row["kind"] == "risk":
        return 1000 * row["active"] / row["active_n"], 1000 * row["control"] / row[
            "control_n"
        ]
    return row["active_rate"], row["control_rate"]


def main():
    [anchor] = json.loads((ROOT / "anchors.json").read_text())
    first = (
        {**anchor, **json.loads((ROOT / "earlier_rates.json").read_text())}
        if anchor["kind"] == "rate"
        else anchor
    )
    a0, c0 = rates(first)
    rr0 = a0 / c0
    earlier_relative = exp(-effect(anchor)[0])
    frozen = pd.read_csv(ROOT / "forecasts.csv").set_index("method")
    rows = []
    for target in json.loads((ROOT / "later.json").read_text()):
        a, c = rates(target)
        rr = a / c
        observed = c - a
        difference = observed - (c0 - a0)
        baseline_component = (c - c0) * (1 - (rr0 + rr) / 2)
        relative_component = (rr0 - rr) * (c0 + c) / 2
        if not isclose(
            difference, baseline_component + relative_component, abs_tol=1e-9
        ):
            raise ValueError("absolute burden decomposition failed")
        rows.append(
            dict(
                trial=target["trial"],
                unit="per 1000 participants"
                if anchor["kind"] == "risk"
                else "per person-year",
                earlier_prevented=c0 - a0,
                later_prevented=observed,
                earlier_relative_at_later_control=c * (1 - earlier_relative),
                primary_at_later_control=c
                * (1 - exp(-frozen.at["primary", "forecast_benefit"])),
                difference=difference,
                control_rate_component=baseline_component,
                crude_ratio_component=relative_component,
            )
        )
    pd.DataFrame(rows).to_csv(ROOT / "absolute.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    main()
