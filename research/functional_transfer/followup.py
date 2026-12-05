"""Apply the original S2 model and reference predictions to S4B airway measurements."""

import pandas as pd
from forecast import ROOT, combine


def predict():
    bars = pd.read_csv(ROOT / "followup_inputs.csv")
    # Figure S4B has a 0–2 axis between y=194 and y=44.
    bars["proxy"] = (bars.smoke_y - bars.treated_y) * (200 / 150)
    bars["point"] = bars.compound
    combine(bars[["compound", "point", "proxy"]])


if __name__ == "__main__":
    predict()
