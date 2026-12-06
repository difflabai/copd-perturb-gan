"""Compute randomized-arm response frequencies and sensitivity to missing outcomes."""

import json
import sys
from math import hypot
from pathlib import Path

from cohort import CONTROL, additional_outcomes

from records import participants

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "treatment_decisions"))
from effects import bounds


def arm_outcomes(frame):
    n = len(frame)
    observed = frame.margin.dropna()
    events = int(observed.ge(0).sum())
    missing = n - len(observed)
    return {
        "randomized": n,
        "measured": len(observed),
        "responded": events,
        "missing": missing,
        "rate_measured": events / len(observed),
        "rate_bounds": [events / n, (events + missing) / n],
    }


def score_interval(ea, na, ec, nc):
    p, q = ea / na, ec / nc
    la, ua = bounds(ea, na)
    lc, uc = bounds(ec, nc)
    return [p - q - hypot(p - la, uc - q), p - q + hypot(ua - p, q - lc)]


def difference(active, control):
    d = active["rate_measured"] - control["rate_measured"]
    lo, hi = active["rate_bounds"]
    clo, chi = control["rate_bounds"]
    answer = {"measured_difference": d, "missing_outcome_bounds": [lo - chi, hi - clo]}
    answer["measured_score_ci95"] = score_interval(
        active["responded"],
        active["measured"],
        control["responded"],
        control["measured"],
    )
    # Envelope of score intervals under every possible binary outcome completion.
    intervals = [
        score_interval(a, active["randomized"], c, control["randomized"])
        for a in range(active["responded"], active["responded"] + active["missing"] + 1)
        for c in range(
            control["responded"], control["responded"] + control["missing"] + 1
        )
    ]
    answer["completion_score_envelope95"] = [
        min(i[0] for i in intervals),
        max(i[1] for i in intervals),
    ]
    return answer


def main():
    data = participants()
    arms = {name: arm_outcomes(group) for name, group in data.groupby("arm")}
    effects = {
        name: difference(arm, arms[CONTROL])
        for name, arm in arms.items()
        if name != CONTROL
    }
    out = {"arms": arms, "effects": effects, "additional": additional_outcomes(data)}
    (ROOT / "outcomes.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
