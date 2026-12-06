"""Map randomized trial records to the two treatment choices and response endpoint."""

import sys
from pathlib import Path

original_path = sys.path.copy()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "functional_response"))
from records import participants

sys.path[:] = original_path


def trial():
    frame = participants()
    labels = {"active": "active", "placebo": "comparator"}
    frame = frame[frame.arm.isin(labels)]
    return frame.assign(
        arm=frame.arm.map(labels),
        secondary=-frame.bcss_changew8,
        allowed_low=-12.0,
        allowed_high=12.0,
    )[["arm", "baseline", "margin", "secondary", "allowed_low", "allowed_high"]]
