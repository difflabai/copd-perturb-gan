"""Apply frozen bronchial coefficient vectors to available basal and LINCS comparisons."""

import argparse

import pandas as pd

from biopsy import weights
from participants import publish
from therapy import BASAL, NAMES, cosine, forecasts


def compare(source, frame, models):
    rows = []
    for rule, v in models.items():
        t, n = cosine(frame, v.to_frame("score"))
        vals = t.loc["score"]
        rank = vals.rank(ascending=False)
        for name in NAMES:
            rows.append(
                {
                    "source": source,
                    "model": rule,
                    "name": name,
                    "genes": n,
                    "measured": name in frame,
                    "ranked": rank.count(),
                    "cosine": vals.get(name),
                    "rank": rank.get(name),
                }
            )
    return pd.DataFrame(rows)


def run(full):
    models = weights()
    lincs = pd.read_csv(BASAL / "lincs.csv.gz", index_col="gene")
    sources = {"cellgemma_320": forecasts(BASAL)["mean"]}
    for prefix in ("all_", "lung_"):
        measured = lincs.filter(regex="^" + prefix)
        sources["lincs_" + prefix[:-1]] = measured.rename(
            columns=lambda x, p=prefix: x[len(p) :]
        )
    if full:
        sources["cellgemma_8192"] = forecasts(BASAL / "extended")["mean"]
    return pd.concat(
        [compare(s, t, models) for s, t in sources.items()], ignore_index=True
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--long", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    out = run(args.long)
    out = out.rename(columns={"measured": "present"})
    print(
        out.loc[out.name.isin(["resveratrol", "genistein", "quercetin"])]
        .round(5)
        .to_string(index=False)
    )
    old = out.loc[out.source != "cellgemma_8192"]
    publish({"connections": old}, args.write and not args.long)
    if args.long:
        publish(
            {"long_connections": out.loc[out.source == "cellgemma_8192"]}, args.write
        )
