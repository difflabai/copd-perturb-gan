import pandas as pd


def read(path, action):
    group = "Group (1= patients with COPD; 2 = healthy elderly)"
    pre = "Overground 1 Saturation Pre (%)"
    a = "Overground 1 Saturation Post (%)"
    b = "Overground 2 Saturation Post (%)"
    d = pd.read_excel(
        path, sheet_name="Database_PLOS", usecols=["Subject", group, pre, a, b]
    )
    d = d.loc[d[group].eq(1)].set_index("Subject")
    if not d[[pre, a, b]].stack().between(40, 100).all():
        raise ValueError("Invalid saturation measurement")
    first = d[a]
    later = d[b]
    y = later.le(88).astype(float).where(later.notna())
    if action == "inputs":
        return pd.DataFrame(
            dict(
                first=first,
                companion=d[pre] - first,
                flag=first.le(88).astype(float).where(first.notna()),
                outcome=y,
            )
        )
    return pd.DataFrame(dict(outcome=y, value=later, arm="Before rehabilitation"))
