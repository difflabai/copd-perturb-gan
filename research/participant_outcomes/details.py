"""Check the released six-week scores and spirometry for internal consistency."""


def trial_audit(data):
    result = {}
    for before, after in [
        ("baseline_adl", "outcome"),
        ("baseline_balance", "POST_BAL"),
        ("PRE_COG", "POST_COG"),
        ("PRE_FEV1", "POST_FEV1"),
        ("PRE_FVC", "POST_FVC"),
        ("PRE_FEV1_FVC", "POST_FEV1_FVC"),
    ]:
        delta = data[after] - data[before]
        result[after] = {
            int(g): dict(
                distinct=int(d.round(7).nunique()),
                mean=float(d.mean()),
                sd=float(d.std()),
                min=float(d.min()),
                max=float(d.max()),
            )
            for g, d in delta.groupby(data.arm)
        }
    for visit in ["PRE", "POST"]:
        x = data[visit + "_FEV1"]
        y = data[visit + "_FVC"]
        recorded = data[visit + "_FEV1_FVC"]
        result[visit + "_spirometry_ranges"] = {
            name: [float(v.min()), float(v.max())]
            for name, v in [("FEV1", x), ("FVC", y), ("ratio", recorded)]
        }
    result["spirometry_flags"] = dict(
        baseline_ratio_above_100=int((data.PRE_FEV1_FVC > 100).sum()),
        baseline_FEV1_at_most_50=int((data.PRE_FEV1 <= 50).sum()),
    )
    numeric_delta = (
        data.loc[data.arm == 1, "outcome"].mean()
        - data.loc[data.arm == 0, "outcome"].mean()
    )
    result["raw_supervised_minus_unsupervised_sensitivity"] = dict(
        if_supervised_coded_1=-numeric_delta, if_supervised_coded_2=numeric_delta
    )
    return result
