"""Post hoc arithmetic checks. No participant linkage or assumed count distribution."""

import argparse

import numpy as np
import pandas as pd

from events import counts, populations
from survival import HERE, save, workbook


def repeat_moderate(treated, admitted, first_treated, first_admitted):
    """How many nonadmitted episodes followed an earlier treated episode?

    The number with a hospital admission as their first treated episode lies
    between zero and all people with an admission. Each remaining person with
    a first treated episode must have a moderate one first. If there are too
    few moderate episodes to put one first for everyone, tighten the lower limit.
    """
    if not (
        0 <= first_admitted <= first_treated <= treated
        and first_admitted <= admitted <= treated
        and (admitted == 0) == (first_admitted == 0)
        and (treated == 0) == (first_treated == 0)
    ):
        raise ValueError("Non-nested endpoints")
    moderate = treated - admitted
    if moderate < first_treated - first_admitted:
        raise ValueError("Too few moderate events")
    return max(0, moderate - first_treated), moderate - first_treated + first_admitted


def burden(d, rows):
    cases = populations(rows, 2)
    any_count, primary, severe = [counts(rows, n) for n in (3, 4, 5)]

    def first(key):
        take = d[(d.endpoint == key) & (d.type == "first")].iloc[0]
        for_total = d[(d.endpoint == key) & (d.type == "all episodes")].iloc[0]
        if not np.array_equal(
            [for_total.control_count, for_total.NAC_count],
            counts(rows, {"treated": 4, "severe": 5, "all": 3}[key]),
        ):
            raise ValueError("Mismatch with Figure 4")
        return np.array([take.control_count, take.NAC_count])

    first_treated = first("treated")
    first_severe = first("severe")
    first("all")
    results = []
    for source, total, treated in [
        ("overall", any_count, primary),
        ("medication subtotal", any_count, counts(rows, 32) + counts(rows, 36)),
        ("smoking subtotal", counts(rows, 39) + counts(rows, 43), primary),
    ]:
        low, high = np.array(
            [
                repeat_moderate(*s)
                for s in zip(treated, severe, first_treated, first_severe)
            ]
        ).T

        def delta(y):
            return 100 * np.diff(y / cases)[0]

        for label, x, y in [
            ("mild", total - treated, total - treated),
            ("moderate", treated - severe, treated - severe),
            ("severe", severe, severe),
            ("treated", treated, treated),
            ("treated after first", treated - first_treated, treated - first_treated),
            ("moderate after first treated", low, high),
        ]:
            if (x < 0).any() or (y < x).any():
                raise ValueError("Invalid bounds")
            results.append(
                {
                    "source": source,
                    "episode": label,
                    "placebo_min": x[0],
                    "placebo_max": y[0],
                    "NAC_min": x[1],
                    "NAC_max": y[1],
                    "min_difference100": delta([y[0], x[1]]),
                    "max_difference100": delta([x[0], y[1]]),
                    "fraction_of_treated_gap": delta(x) / delta(treated)
                    if label == "treated after first"
                    else np.nan,
                }
            )
    return pd.DataFrame(results)


def prior(rows):
    strata = ["prior exacerbation", "none reported"]
    cases = populations(rows, 2)
    n = np.array([populations(rows, i) for i in (46, 50)])
    if not np.array_equal(n.sum(axis=0), cases):
        raise ValueError("Unexpected group sizes")
    prop = n.sum(axis=1) / cases.sum()
    out = []
    for t, key in enumerate(["any", "treated", "severe"]):
        events = np.array([counts(rows, i + t) for i in (47, 51)])
        if not np.array_equal(events.sum(axis=0), counts(rows, 3 + t)):
            raise ValueError("Unexpected total")
        rate = 100 * events / n
        for ix, label in enumerate(strata):
            out.append(
                {
                    "endpoint": key,
                    "baseline": label,
                    "placebo_n": n[ix, 0],
                    "NAC_n": n[ix, 1],
                    "placebo_count": events[ix, 0],
                    "NAC_count": events[ix, 1],
                    "placebo_per100": rate[ix, 0],
                    "NAC_per100": rate[ix, 1],
                    "diff_per100": np.diff(rate[ix])[0],
                    "pooled_fraction": prop[ix],
                    "contribution_per100": prop[ix] * np.diff(rate[ix])[0],
                }
            )
        std = prop @ rate
        out.append(
            {
                "endpoint": key,
                "baseline": "common mix",
                "placebo_per100": std[0],
                "NAC_per100": std[1],
                "diff_per100": np.diff(std)[0],
            }
        )
    return pd.DataFrame(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    w = workbook()
    rows = list(w["Figure 4"].values)
    w.close()
    for name, df in [
        ("bounds", burden(pd.read_csv(HERE / "counts.csv"), rows)),
        ("history", prior(rows)),
    ]:
        save(name + ".csv", df, args.write)
        print(df.round(4).to_string(index=False))
