"""Recover clinical comparisons, check omission effects and replay additional inputs."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import outside_design as d
    import outside_eval as grade
    import outside_fit as fit
    import outside_join as j
    from outside_search import OUT, rows, save
require_local(fit, d, grade, j)
IL = "NCT01315249"
LA = "NCT01709903"
FL = "NCT01782326"
RE = "NCT02867761"
TRIALS = {IL: "ILLUMINATE", LA: "LANTERN", FL: "FLAME", RE: "RETHINC"}
COMMON = "glycopyrronium|indacaterol"
PLAIN = "plain_3000"
ALT = "smooth_linear_3000"


def tab(folder):
    d.frozen(folder)
    primary = next(a for a in d.reviewed() if a["trial"] == LA)

    def extract(trial, index, visit, counts="", analysis=0):
        m = d.study(folder, trial)["resultsSection"]["outcomeMeasuresModule"][
            "outcomeMeasures"
        ][index - 1]
        record = dict(
            primary,
            y_index=index,
            y_row=visit,
            y_n=counts,
            y_effect=analysis,
            y_scale=1,
        )
        result = d.selected(m, record, "y")
        return dict(trial=trial, index=index, visit=visit, **result)

    results = [
        extract(IL, 6, 2, "211|216"),
        extract(LA, 2, 1),
        extract(LA, 6, 2, "354|342"),
        extract(FL, 3, 1, analysis=1),
        extract(RE, 1, 1, analysis=1),
        extract(RE, 5, 1),
    ]
    for k, r in enumerate(results):
        if k in (0, 2) and (
            "26" not in r["row"] or not ("SGRQ" in r["name"] or "George" in r["name"])
        ):
            raise ValueError("Expected 26 weeks")
        if k in (0, 2) and (k == 2) != ("LOCF" in r["row"]):
            raise ValueError("Check imputation")
        if k == 1 and (
            "Trough" not in r["name"] or "superiority" not in r["name"].lower()
        ):
            raise ValueError("Wrong trough result")
        if k == 3 and (r["analysis"] != "Rate Ratio" or "Moderate" not in r["name"]):
            raise ValueError("Wrong rate")
        if k == 4 and (
            "Treatment Failure" not in r["name"] or "Odds Ratio" not in r["analysis"]
        ):
            raise ValueError("Wrong response")
    return results


def safety():
    events = rows(OUT / "events.csv")
    flow = rows(OUT / "flow.csv")
    out = []

    def add(trial, period, measure, a, n, c, m):
        y, k, z, l = map(int, (a, n, c, m))
        out.append(
            dict(
                trial=trial,
                name=TRIALS[trial],
                period=period,
                measure=measure,
                left=y,
                n=k,
                right=z,
                n0=l,
                left_pct=100 * y / k,
                right_pct=100 * z / l,
                **j.risks(y, k, z, l),
            )
        )

    for trial in TRIALS:
        for measure in ["serious"] if trial == RE else ["serious", "serious pneumonia"]:
            u, v = sorted(
                [r for r in events if r["trial"] == trial and r["measure"] == measure],
                key=lambda s: s["arm"],
            )
            if [u["arm"], v["arm"]] != ["EG000", "EG001"]:
                raise ValueError("Wrong arms")
            add(trial, "Safety", measure, u["people"], u["n"], v["people"], v["n"])
        for period in (
            ["Planned Treatment Epoch", "Double-blind Treatment"]
            if trial == FL
            else ["Overall Study"]
        ):
            sub = [r for r in flow if r["trial"] == trial and r["period"] == period]
            ix = {(r["measure"], r["arm"]): int(r["people"]) for r in sub}
            if len(ix) != len(sub):
                raise ValueError("Duplicated flow")
            for m in ("NOT COMPLETED", "Adverse Event", "Death"):
                if (m, "FG000") in ix and (m, "FG001") in ix:
                    add(
                        trial,
                        period,
                        m,
                        ix[m, "FG000"],
                        ix["STARTED", "FG000"],
                        ix[m, "FG001"],
                        ix["STARTED", "FG001"],
                    )
    [r] = [
        s
        for s in rows(OUT / "other_endpoints.csv")
        if s["trial"] == RE and s["index"] == "1"
    ]
    add(
        RE,
        "12 weeks",
        "Improvement without treatment failure",
        float(r["left_value"]),
        r["left_n"],
        float(r["right_value"]),
        r["right_n"],
    )
    return out


def load_draw(src, num, m):
    path = src / f"net-{num}" / "3000.npz"
    seed = int(m.seed)
    fit.reproduce(path, seed, m.params_sha256, m.draw_sha256)
    net = fit.a.model(seed, "v17")
    with np.load(path, allow_pickle=False) as data:
        for name, block in (("G", net.G), ("prior", net.prior)):
            block.load_state_dict(
                {
                    k: (
                        torch.from_numpy(data[name + "." + k])
                        if torch.is_tensor(v)
                        else json.loads(str(data[name + "." + k]))
                    )
                    for k, v in block.state_dict().items()
                },
                strict=True,
            )
    g = fit.a.draw(net, seed)
    if fit.a.digest(g.tobytes()) != m.draw_sha256:
        raise ValueError("Replay differs")
    return g


def comparisons(src):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    _, runs, _ = fit.locked()
    _, anchor, mirrored, _, sd, _ = fit.training(COMMON)
    if set(anchor.trial) != {LA, FL}:
        raise ValueError("Require blinded model")
    a, b, c = rows(OUT / "other_endpoints.csv")[:3]
    target = fit.read(OUT / "graded.csv").set_index("trial")
    # 103 mL and 75 mL are externally reported. See OUTSIDE_METHODS.md for source tables.
    q = pd.DataFrame(
        [
            {"trial": trial, "x": x, "origin": source, "y": y}
            for trial, x, y, source in [
                (
                    IL,
                    103,
                    -float(a["change"]),
                    "published trough with posted arm scores",
                ),
                (IL, 103, 1.24, "published contrasts"),
                (LA, target.at[LA, "x"], target.at[LA, "y"], "primary"),
                (
                    LA,
                    1000 * float(b["change"]),
                    -float(c["change"]),
                    "other trough and carry-forward",
                ),
                (LA, 75, 0.69, "published contrasts"),
                (FL, target.at[FL, "x"], target.at[FL, "y"], "primary"),
            ]
        ]
    )
    q["key"] = anchor.key.iloc[0]
    q["drug"] = anchor.drug.iloc[0]
    x = q[fit.KEYS]
    for method in ["smooth", "plain"]:
        scores = []
        for seed in fit.SEEDS:
            num = fit.tasks().index((COMMON, method, seed))
            m = runs[
                (runs.scope == COMMON)
                & (runs.method == method)
                & (runs.seed == seed)
                & (runs.step == 3000)
            ]
            [row] = list(m.itertuples())
            scores.append(fit.predict(x, load_draw(src, num, row), sd).pred)
        col = method + "_3000"
        q[col] = np.mean(np.array(scores), axis=0)
        keep = q[q.origin == "primary"]
        np.testing.assert_allclose(
            keep[col], target.loc[keep.trial, col], rtol=1e-12, atol=1e-13
        )
    a, b = fit.a.simple(mirrored, x), fit.a.simple(mirrored, x.assign(x=-x.x))
    q["local"] = (a.local - b.local) / 2
    q["origin_line"] = (a.origin - b.origin) / 2
    return q


def extra_scopes(t):
    if t.trial.eq("NCT05310071").any() or any(
        r["trial"] == "NCT05310071" for r in rows(d.TRAIN)
    ):
        raise ValueError("Remove prespecified outlier")
    hit = t.drug.str.contains("device")
    yield "different_active", t[(t.head_to_head == 1) & ~hit]
    yield "different_active_changes", t[(t.head_to_head == 1) & ~hit & (t.final == 0)]
    yield "without_devices", t[~hit]
    yield "without_qva149_vs_sfc", t[t.scope != COMMON]
    yield "at_least_100", t[t.min_n >= 100]
    yield "longer", t[~t.visit.isin(["4 weeks", "8 weeks"])]
    yield "observed_over_one", t[t.y.abs() > 1]
    yield "observed_over_two", t[t.y.abs() > 2]
    yield (
        "different_regimens",
        t[~t.trial.isin(["NCT00975195", "NCT02603393", "NCT01978145", "NCT02729051"])],
    )
    yield "at_least_50ml", t[t.x.abs() >= 50]


def deltas():
    data = fit.read(OUT / "graded.csv")
    if not np.array_equal(np.sign(data.x), np.sign(data.smooth_3000)):
        raise ValueError("Airflow benchmark")
    results = []
    for scope, t in itertools.chain(grade.summarize(data), extra_scopes(data)):
        if t.empty:
            continue
        methods = [
            "zero",
            "local",
            "origin",
            ALT,
            "smooth_3000",
            PLAIN,
            PLAIN + "_22",
            PLAIN + "_251",
            "unpaired_3000",
        ]
        e = t[methods].subtract(t.y, axis=0).abs().groupby(t.key).mean()
        sample = np.random.default_rng(20261221).multinomial(
            len(e), np.full(len(e), 1 / len(e)), size=10000
        )
        for name in methods:
            diff = e[PLAIN] - e[name]
            loss = diff.mean()
            leave = (diff.sum() - diff) / (len(e) - 1) if len(e) > 1 else None
            lo, hi = (
                np.quantile(sample @ diff.to_numpy() / len(e), [0.025, 0.975])
                if len(e) > 1
                else [None, None]
            )
            results.append(
                {
                    "scope": scope,
                    "method": name,
                    "trials": len(t),
                    "groups": len(e),
                    "error": e[name].mean(),
                    "direction": int((t[name] * t.y > 0).sum()),
                    "plain_error": e[PLAIN].mean(),
                    "plain_wins": int((diff < 0).sum()),
                    "plain_delta": loss,
                    "lower": lo,
                    "upper": hi,
                    "plain_better_omissions": int((leave < 0).sum())
                    if leave is not None
                    else None,
                    "worst_delta": leave.max() if leave is not None else None,
                }
            )
    return pd.DataFrame(results)


def run(folder, cache, check):
    fit.locked()
    if folder:
        save(OUT / "other_endpoints.csv", tab(folder), check)
    if cache:
        fit.publish(OUT / "other_forecasts.csv", comparisons(cache), check)
    if (not folder or not cache) and not check:
        raise ValueError("Supply registry and model cache")
    save(OUT / "arm_events.csv", safety(), check)
    fit.publish(OUT / "extra_errors.csv", deltas(), check)
    paths = [
        "outside_lung.py",
        *[
            "outside/" + p
            for p in (
                "evaluation.json",
                "events.csv",
                "flow.csv",
                "other_endpoints.csv",
                "other_forecasts.csv",
                "arm_events.csv",
                "extra_errors.csv",
            )
        ],
    ]
    fit.publish(OUT / "lung.json", {p: fit.stamp(OUT.parent / p) for p in paths}, check)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, nargs="?")
    cli.add_argument("cache", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
