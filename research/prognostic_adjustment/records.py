import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "everyday_function"))
import trial_source


def read_trial(path):
    d = trial_source.read_trial(path).reset_index(drop=True)
    return (
        d.rename(
            columns={
                "baseline": "companion",
                "walk_baseline": "baseline",
                "secondary": "followup",
            }
        )
        .assign(
            outcome=lambda x: x.followup,
            arm=lambda x: x.arm.replace({"endurance alone": "Endurance alone"}),
        )[["arm", "baseline", "companion", "outcome"]]
        .apply(lambda v: v if v.name == "arm" else v.astype(float))
    )
