"""Post-scoring sensitivity to every baseline distribution with the specified moments."""

import argparse

import numpy as np
import pandas as pd
from scipy.optimize import linprog

from forecast import conditional
from source import HERE, csv_file


def bounds():
    rows = []
    groups = pd.read_csv(HERE / "baselines.csv")
    for group in groups.query("group!='impact'").itertuples():
        x = np.arange(group.min_m, group.max_m + 1)
        z = (x - group.mean_m) / group.sd_m
        equations = np.vstack((np.ones(len(x)), z, z**2))
        results = []
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"elective-primary-{seed}.npz") as archive:
                pairs = (
                    archive["draws_3000"].astype(float) * archive["sd"]
                    + archive["mean"]
                )
                results.append(conditional(pairs, x, 0.05))
        means = np.mean(results, axis=0)
        for name, curve in zip(("mean_change_m", "probability"), means.T):
            for label, direction in (("minimum", 1), ("maximum", -1)):
                opt = linprog(
                    direction * curve,
                    A_eq=equations,
                    b_eq=[1, 0, 1],
                    bounds=(0, None),
                    method="highs",
                )
                if not opt.success:
                    raise ValueError(opt.message)
                np.testing.assert_allclose(equations @ opt.x, [1, 0, 1], atol=1e-7)
                assert np.min(opt.x) > -1e-8
                dual = opt.eqlin.marginals
                assert np.all(equations.T @ dual <= direction * curve + 1e-7)
                np.testing.assert_allclose(dual @ [1, 0, 1], opt.fun, atol=1e-7)
                active = opt.x > 1e-9
                rows.append(
                    dict(
                        group=group.group,
                        endpoint=name,
                        bound=label,
                        value=opt.x @ curve,
                        baseline_metres=" ".join(str(int(k)) for k in x[active]),
                        masses=" ".join(f"{v:.10g}" for v in opt.x[active]),
                    )
                )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    csv_file(bounds(), "moment_bounds.csv", p.parse_args().write)
