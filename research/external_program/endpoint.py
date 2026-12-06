from math import exp, log


def estimate(row):
    ratio = row["rate_ratio"]
    if not 0 < row["lower95"] < ratio < row["upper95"]:
        raise ValueError("Unexpected rate ratio or confidence interval")
    return -log(ratio), log(row["upper95"] / row["lower95"]) / 3.92


def clinical_scale(effect, row):
    return exp(-effect)
