"""Compare membership of each response set across the original UK tables."""

import argparse

import numpy as np
import pandas as pd

from source import HERE, table


def audit(write):
    p = (
        pd.read_csv(HERE / "patients.csv", keep_default_na=False, na_values=[""])
        .dropna(subset=["walk_m"])
        .set_index("patient")
    )
    flags = (
        pd.read_csv(HERE / "published_flags.csv")
        .set_index("patient")
        .loc[p.index]
        .astype(bool)
    )
    observed = pd.DataFrame(
        {
            "fev1_gain": p.fev1_pct > 15,
            "rv_gain": p.rv_l < -0.35,
            "walk_gain": p.walk_m > 26,
            "sgrq_gain": p.sgrq_change < -4,
            "endurance_gain": p.endurance_s > 105,
        }
    )
    a = []
    decisions = []
    for label in observed.columns:
        for person in p.index:
            a.append(
                (
                    person,
                    p.loc[person, "cv"],
                    label,
                    int(observed.loc[person, label]),
                    int(flags.loc[person, label]),
                    bool(observed.loc[person, label] != flags.loc[person, label]),
                )
            )
    table(
        pd.DataFrame(
            a,
            columns=[
                "patient",
                "cv",
                "endpoint",
                "from_values",
                "published_flag",
                "disagrees",
            ],
        ),
        "flag_audit.csv",
        write,
    )
    for name, df in [("table7", observed), ("table8", flags)]:
        for group, mask in [
            ("all", np.ones(len(p), bool)),
            ("absent", p.cv == "No"),
            ("indeterminate", p.cv == "NA"),
            ("present", p.cv == "Yes"),
            ("nonpositive", p.cv != "Yes"),
        ]:
            x = df[mask]
            joint = x.walk_gain & x.sgrq_gain
            decisions.append(
                (
                    name,
                    group,
                    len(x),
                    x.fev1_gain.sum(),
                    x.walk_gain.sum(),
                    x.sgrq_gain.sum(),
                    joint.sum(),
                    (x.walk_gain & ~x.fev1_gain).sum(),
                    (joint & ~x.fev1_gain).sum(),
                    (x.fev1_gain & ~x.walk_gain).sum(),
                )
            )
    table(
        pd.DataFrame(
            decisions,
            columns=[
                "source",
                "subset",
                "measured",
                "spirometry",
                "walking",
                "health",
                "joint",
                "walking_without_spirometry",
                "joint_without_spirometry",
                "spirometry_without_walking",
            ],
        ),
        "paired_outcomes.csv",
        write,
    )
    fig = pd.read_csv(HERE / "figure_walk.csv")
    # Compare multiset frequencies. Jitter and symbol overlap do not supply identities.
    n1 = p.walk_m.value_counts().rename("observed_table7")
    n2 = fig[fig.arm == "valve"].walk_rounded_m.value_counts().rename("figure_valve")
    table(
        pd.concat([n1, n2], axis=1)
        .fillna(0)
        .astype(int)
        .rename_axis("walk_m")
        .sort_index()
        .reset_index(),
        "walk_value_audit.csv",
        write,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    audit(cli.parse_args().write)
