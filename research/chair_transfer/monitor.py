"""Compare in-test oxygen nadirs with readings at the end and one minute later."""

import argparse
from pathlib import Path

import pandas as pd
from chairs import save, source


def measure(cache, write):
    d = pd.read_csv(source(cache), sep=";")
    visits = []
    for k in (1, 2):
        adjusted = d.rand_result.eq(1) if k == 1 else d.rand_result.eq(0)
        visits.append(
            pd.DataFrame(
                {
                    "id": d.record_id,
                    "adjusted": adjusted,
                    "nadir": d[f"spo2_deep_{k}"],
                    "end": d[f"spo2_e_{k}"],
                    "recovery": d[f"spo2_1m_{k}"],
                }
            )
        )
    tests = pd.concat(visits, ignore_index=True)
    rows = []
    for name, g in [
        ("both chairs", tests),
        ("adjusted", tests[tests.adjusted]),
        ("standard", tests[~tests.adjusted]),
    ]:
        for when in ["end", "recovery"]:
            valid = g.dropna(subset=["nadir", when])
            if when == "end":
                # One end value of 2% conflicts with its in-test nadir of 91%.
                valid = valid.loc[valid.end.ge(valid.nadir)]
            low = valid.nadir.le(88)
            single = valid[when].le(88)
            rows.append(
                (
                    name,
                    when,
                    len(valid),
                    len(g) - len(valid),
                    sum(low),
                    sum(low & single),
                    sum(low & ~single),
                    valid.loc[low & ~single, "id"].nunique(),
                    sum(~low & single),
                )
            )
    save(
        pd.DataFrame(
            rows,
            columns=[
                "stratum",
                "time",
                "tests",
                "unusable_reading",
                "low_nadir",
                "detected_low",
                "missed_low",
                "patients_with_miss",
                "single_reading_only_low",
            ],
        ),
        "oxygen_timing",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    measure(a.cache, a.write)
