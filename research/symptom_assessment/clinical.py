"""Report linked dyspnea outcomes and dropout bounds for randomized comparisons."""

import json
import sys

import pandas as pd
from prepare import ROOT, participants

sys.path.insert(0, str(ROOT.parent))
from absolute_benefit.score import risk_difference


def main():
    d = participants()
    allocation_path = ROOT.parent / "functional_followup/allocation.json"
    allocation = json.loads(allocation_path.read_text())
    active_n, control_n = (allocation["randomized"][k] for k in ("ACBT + WBBE", "WBBE"))
    arms, cells, contrasts = [], [], []
    for panel, data in [
        ("all completers", d),
        ("baseline FEV1/FVC <70%", d[d.ratio.lt(70)]),
    ]:
        by_method = {}
        for arm, g in data.groupby("arm"):
            h = g.dropna(
                subset=["baseline", "outcome", "companion", "followup_companion"]
            )
            d12 = h.baseline - h.outcome
            mmrc = h.companion - h.followup_companion
            arms.append(
                {
                    "group": panel,
                    "arm": arm,
                    "people": len(g),
                    "both_scales_paired": len(h),
                    "mean_d12_improvement": d12.mean(),
                    "mean_mmrc_improvement": mmrc.mean(),
                    "recorded_ratio_ge70": g.ratio.ge(70).sum(),
                }
            )
            for t in (3, 6):
                for improved, a in h.groupby(mmrc.ge(1)):
                    cells.append(
                        {
                            "group": panel,
                            "arm": arm,
                            "d12_threshold": t,
                            "mmrc_improved": improved,
                            "people": len(a),
                            "d12_improved": (a.baseline - a.outcome).ge(t).sum(),
                        }
                    )
                by_method[arm, t] = (int(d12.ge(t).sum()), len(h))
        for t in (3, 6):
            a, n = by_method[1, t]
            c, m = by_method[0, t]
            low, delta, high = risk_difference(a, n, c, m)
            result = {
                "group": panel,
                "d12_threshold": t,
                "active_events": a,
                "active_n": n,
                "control_events": c,
                "control_n": m,
                "risk_difference": delta,
                "lower95": low,
                "upper95": high,
            }
            if panel == "all completers":
                # Four intervention and three comparator participants left after one month.
                result.update(
                    randomized_min=a / active_n - (c + control_n - m) / control_n,
                    randomized_max=(a + active_n - n) / active_n - c / control_n,
                )
            contrasts.append(result)
    for name, rows in [("arms", arms), ("linked", cells), ("contrasts", contrasts)]:
        pd.DataFrame(rows).to_csv(
            ROOT / (name + ".csv"), index=False, float_format="%.8f"
        )


if __name__ == "__main__":
    main()
