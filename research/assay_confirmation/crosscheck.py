"""Check the locked secondary-screen dose omissions against the earlier direct assay."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "assay_clearance"


def run():
    pairs = pd.read_csv(ROOT / "pairs.csv")
    labels = pd.read_csv(PREVIOUS / "external_outcomes.csv")[["point", "r5"]]
    frozen = pd.read_csv(PREVIOUS / "external_prefixes.csv")
    rows = (
        frozen[["point", "method", "policy", "prefix_end"]]
        .merge(pairs, on="point", validate="many_to_one")
        .merge(labels, on="point", validate="many_to_one")
    )
    rows["omit_2_5"] = rows.prefix_end >= 5
    rows["primary_loss"] = rows.primary <= -1
    rows["matched_secondary_loss"] = rows.secondary <= -1
    rows["seven_dose_secondary_loss"] = rows.r5 <= -1
    summaries = []
    for (method, policy), ds in rows.groupby(["method", "policy"]):
        chosen = ds[ds.omit_2_5]
        summaries.append(
            {
                "method": method,
                "policy": policy,
                "comparable_parents": len(ds),
                "omitted_at_2_5": len(chosen),
                "original_secondary_losses": chosen.seven_dose_secondary_loss.sum(),
                "matched_secondary_losses": chosen.matched_secondary_loss.sum(),
                "earlier_primary_losses": chosen.primary_loss.sum(),
                "primary_only_losses": (
                    chosen.primary_loss & ~chosen.matched_secondary_loss
                ).sum(),
                "secondary_only_losses": (
                    ~chosen.primary_loss & chosen.matched_secondary_loss
                ).sum(),
            }
        )
    pd.DataFrame(summaries).to_csv(ROOT / "omission_audit.csv", index=False)
    markers = rows.pivot(index="point", columns=["method", "policy"], values="omit_2_5")
    markers.columns = ["_".join(c) for c in markers.columns]
    compounds = pairs.merge(labels, on="point", validate="one_to_one").merge(
        markers, on="point", validate="one_to_one"
    )
    compounds["matched_equals_curve"] = np.isclose(
        compounds.secondary, compounds.r5, rtol=0, atol=1e-8
    )
    compounds.to_csv(
        ROOT / "omission_by_compound.csv", index=False, float_format="%.12g"
    )
    lines = pd.read_csv(ROOT / "line_pairs.csv")
    if lines.duplicated(["point", "line"]).any():
        raise ValueError("Duplicate compound and cell line")
    primary_low, secondary_low = lines.primary <= -1, lines.secondary <= -1
    counts = lines.assign(
        primary_low=primary_low,
        secondary_low=secondary_low,
        both_low=primary_low & secondary_low,
        primary_only=primary_low & ~secondary_low,
        secondary_only=secondary_low & ~primary_low,
    ).groupby("point")
    summary = counts[
        ["primary_low", "secondary_low", "both_low", "primary_only", "secondary_only"]
    ].sum()
    summary["lines"] = counts.size()
    summary["discordant_lines"] = summary.primary_only + summary.secondary_only
    summary.to_csv(ROOT / "line_disagreement.csv")


if __name__ == "__main__":
    run()
