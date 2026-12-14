"""After scoring, test whether the discrete event threshold explains the failure."""

import argparse

import numpy as np
import pandas as pd
import torch

from accuracy import FINAL, evaluate, frozen, losses
from forecast import SIZES, config, digest, fit, weight
from survival import ARMS, HERE, km, metrics, read_time, save, training


def alternatives(day, p, w, mean):
    """Fractional event mass or a cut fixed by training prevalence.

    A fractional event has complementary censoring mass at the same time.
    """
    if not (0 < mean < 1) or not np.isfinite(p).all():
        raise ValueError("Check the training split")
    u = np.clip(p, 0, 1)
    soft = km(np.tile(day, 2), np.repeat([1, 0], len(day)), np.r_[w * u, w * (1 - u)])
    threshold = np.quantile(p, 1 - mean)
    quantile = km(day, (p >= threshold).astype(int), w)
    return {"fractional": metrics(soft), "prevalence": metrics(quantile)}


def diagnostics(data):
    torch.set_num_threads(1)
    cfg = config()
    source = pd.read_csv(HERE / "fit_checks.csv").set_index(
        ["fold", "size", "seed", "step"], verify_integrity=True
    )
    checks = []
    rows = []
    for f in range(3):
        for size in SIZES:
            train = training(data, f, size)
            for seed in cfg["seeds"]:

                def inspect(step, raw, value, mu, sd, f=f, size=size, seed=seed):
                    if digest(raw) != source.loc[(f, size, seed, step), "draw"]:
                        raise ValueError("New draw")
                    p = value[:, 2]
                    t = np.maximum(0, np.rint(value[:, 1])).astype(int)
                    checks.append(
                        {
                            "fold": f,
                            "size": size,
                            "seed": seed,
                            "step": step,
                            "training_event": mu[2],
                            "minimum": p.min(),
                            "average": p.mean(),
                            "maximum": p.max(),
                            "fractional": np.clip(p, 0, 1).mean(),
                            "hard": (p >= 0.5).mean(),
                            "correlation_day": np.corrcoef(p, t)[0, 1],
                            "fraction_before365": np.mean(t <= 365),
                        }
                    )
                    if step == 3000:
                        for j, a in enumerate(ARMS):
                            w = weight(raw[:, 0], (j - mu[0]) / sd[0])
                            for k, items in alternatives(t, p, w, mu[2]).items():
                                rows.append(
                                    dict(fold=f, size=size, arm=a, model=k, **items)
                                )

                fit(train, f, size, seed, False, cfg, inspect)
    result = (
        pd.DataFrame(rows)
        .groupby(["fold", "size", "arm", "model"], as_index=False)
        .mean()
    )
    if len(result) != 24:
        raise ValueError("Missing alternate decoder")
    # Same held people, allocation, times, resampling and censoring model.
    fore = frozen()
    fore = fore[fore.model.isin(["arm", FINAL])]
    err, _, _ = losses(data, pd.concat([fore, result], ignore_index=True))
    scores, _ = evaluate(data, err)
    return (
        pd.DataFrame(checks),
        result,
        scores.drop(columns="passes").rename(
            columns={
                "advantage": "alternative_minus_frozen",
                "relative_gain": "relative_gain_of_frozen",
            }
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    tabs = diagnostics(read_time())
    for name, table in zip(["decoder", "alternative", "diagnostic_brier"], tabs):
        save(name + ".csv", table, args.write)
    print(tabs[0].loc[tabs[0].step == 3000].round(3).to_string(index=False))
    print(tabs[2].round(5).to_string(index=False))
