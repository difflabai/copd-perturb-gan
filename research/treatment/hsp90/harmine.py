"""Follow up the sole two-dose hit on the IL-13 endpoint, keeping all locked slots."""

import argparse
import gzip
import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from curve_input import panel, raw_curve
from evaluate import locked, observed
from airway_input import HERE, CORE, save, matrix, arm
from background import STUDIES
from patient import groups
from paired_stats import unit
from responses import average, opposition
from network_check import HARMINE
# isort: on

FILES = {
    "GPL3732_family.soft.gz": "bfa216ef0366f081b51174c0b4294fff786d2e94dfa555c08cd91c76859146ad",
    "GSE4804_series_matrix.txt.gz": "387f0503a50e6c16eb2b0aa0b8450080f600706185ab5fbcbb74d92168d78f5c",
}
MARKERS = ["POSTN", "CLCA1", "SERPINB2", "MUC5AC"]
IDS = ["GSM108353", "GSM108360", "GSM108361"]
CONDITIONS = ["0.37", "1.11", "3.33", "10"]


def geo(folder, prefix):
    (name,) = [k for k in FILES if k.startswith(prefix)]
    payload = (folder / name).read_bytes()
    if hashlib.sha256(payload).hexdigest() != FILES[name]:
        raise ValueError("Mismatched public array file")
    raw = gzip.decompress(payload).decode("latin1")
    kind = "platform" if name.startswith("GPL") else "series_matrix"
    block = raw.split("!" + kind + "_table_begin\n", 1)[1].split(
        "!" + kind + "_table_end", 1
    )[0]
    return pd.read_csv(
        io.StringIO(block),
        sep="\t",
        index_col=0,
        keep_default_na=False,
        na_values=["", "null", "NA"],
        float_precision="round_trip",
    )


def external(folder, challenge, write):
    probes = geo(folder, "GPL")
    t = geo(folder, "GSE")[IDS]
    if not t.index.equals(probes.index) or not t.index.is_unique or len(t) != 23040:
        raise ValueError("Platform alignment")
    symbols = probes.Description.str.extract(r"^(\S+) - ", expand=False)
    samples = (
        t.mul([1, 1, -1], axis=1)
        .groupby(symbols)
        .median()
        .replace([np.inf, -np.inf], np.nan)
        .dropna()
    )
    use = challenge.dropna().index.intersection(samples.index)
    if len(use) < 500:
        raise ValueError(f"Only {len(use)} landmarks")
    x = samples.loc[use]
    common = x.mean(1)
    checks = samples.reindex(MARKERS)
    save(HERE / "bronchial_check.csv", checks.reset_index(names="gene"), write)
    signs = checks.mean(1).dropna()
    corr = float(unit(common.values) @ unit(challenge.loc[use].values))
    summary = {
        "available": len(samples),
        "landmarks": len(common),
        "alignment": corr,
        "markers": len(signs),
        "marker_median": float(signs.median()) if len(signs) > 0 else None,
        "interpretable": bool(len(signs) > 0 and corr > 0 and signs.median() > 0),
    }
    print("Second study", summary, flush=True)
    save(HERE / "bronchial.json", summary, write)
    return x, summary["interpretable"]


def matrices(labels):
    z = observed(labels, False, False)
    m, x = raw_curve(panel(), False, False, True)
    m["use"] = np.where(m.pert_dose.between(0.36, 0.38), "0.37", "3.33")
    if (
        not m.key.isin(labels.index).all()
        or not m.pert_dose.between(3.30, 3.36).eq(m.use.eq("3.33")).all()
    ):
        raise ValueError("Additional exposure")
    if not x.columns.equals(z["target"].columns):
        raise ValueError("Different profiles")
    out = {"1.11": z["lower"], "10": z["target"]}
    for k in ["0.37", "3.33"]:
        a = average(x, m, labels.index, k)
        out[k] = pd.DataFrame(a, index=labels.index, columns=x.columns)
    if any(a.loc[HARMINE].isna().any() for a in out.values()):
        raise ValueError("Unavailable harmine")
    return out


def yield_tests(res, scores, threshold, write):
    series = pd.DataFrame(scores)
    rows = []
    for k in CONDITIONS:
        avail = series[k].dropna()
        both = series.loc[series[["0.37", "3.33"]].notna().all(axis=1), k].dropna()
        for group, pool in (("available", avail), ("both additional", both)):
            if len(pool) == 0:
                raise ValueError("Missing condition")
            for method, keys in res.items():
                t = pool.reindex(keys)
                passed = t[t > threshold]
                rows.append(
                    {
                        "method": method,
                        "um": k,
                        "group": group,
                        "panel": len(pool),
                        "positives": (pool > threshold).sum(),
                        "measured": int(t.count()),
                        "unknown": int(t.isna().sum()),
                        "hits": len(passed),
                        "upper": len(passed) + t.isna().sum(),
                        "hit_keys": " ".join(passed.index),
                    }
                )
    t = pd.DataFrame(rows)
    save(HERE / "extra_yield.csv", t, write)


def colcheck(k, data, challenge, direct, people, smoke, fresh, threshold):
    a = data.dropna()
    if HARMINE not in a.index:
        raise ValueError("Missing compound")
    x = a.values
    out = pd.DataFrame(index=a.index)
    out["opposition"] = opposition(x, challenge.values)
    out["above"] = out.opposition > threshold
    out["basal"] = opposition(x, direct.values)
    y = people.loc[:, challenge.dropna().index].values
    xr = a.loc[:, challenge.dropna().index].values
    removal = -(unit(xr) @ unit(y.sum(0) - y).T)
    out["omit_low"] = removal.min(1)
    out["omit_high"] = removal.max(1)
    out["positive_people"] = (-(unit(xr) @ unit(y).T) > 0).sum(1)
    for name, axis in smoke.items():
        out[name] = unit(a[axis.index]) @ unit(axis)
    out["weakest"] = out[list(smoke)].min(axis=1)
    q = unit(a.loc[:, fresh.index])
    for j in fresh:
        out[j] = -q @ unit(fresh[j])
        out["omit_" + j] = -q @ unit(fresh.drop(columns=[j]).mean(1))
    out["external"] = -q @ unit(fresh.mean(1))
    if len(out) < 2:
        raise ValueError("No same-concentration reference")
    out["percentile"] = 100 * (out.external.rank(method="average") - 1) / (len(out) - 1)
    out["um"] = k
    return out.reset_index(names="key")


def main(data, write):
    f = data / "hsp90"
    reg, labels, _, threshold = locked()

    def axis(file, col):
        return pd.read_csv(
            file, keep_default_na=False, na_values=[""], float_precision="round_trip"
        ).set_index("gene", verify_integrity=True)[col]

    challenge = axis(HERE / "challenge.csv", "il13_minus_vehicle")
    direct = axis(CORE / "direction.csv", "direct")
    fresh, usable = external(f / "harmine", challenge, write)
    z = matrices(labels)
    y = np.log2(matrix(f, True) + 1)
    people = arm(y, 2, "IL13") - arm(y, 2, "Vehicle")
    smoke = {}
    for study, exposure, pos, neg in groups(data):
        if study not in STUDIES:
            continue
        use = direct.dropna().index.intersection(pos.columns)
        smoke[study + "_" + exposure] = pos[use].mean() - neg[use].mean()
    if len(smoke) != 4:
        raise ValueError("Missing strata")
    t = []
    scores = {}
    for k in CONDITIONS:
        a = z[k]
        np.testing.assert_array_equal(a.columns, challenge.index)
        np.testing.assert_array_equal(a.columns, direct.index)
        out = colcheck(k, a, challenge, direct, people, smoke, fresh, threshold)
        t.append(out)
        scores[k] = out.set_index("key", verify_integrity=True).opposition
    actual = pd.read_csv(HERE / "observed.csv", float_precision="round_trip").set_index(
        "key", verify_integrity=True
    )
    for k, c in [("10", "target"), ("1.11", "lower")]:
        np.testing.assert_allclose(
            scores[k].reindex(actual.index), actual[c], atol=1e-12, equal_nan=True
        )
    yield_tests(reg, scores, threshold, write)
    out = pd.concat(t, ignore_index=True)
    save(HERE / "dose_comparison.csv", out, write)
    h = out[out.key == HARMINE]
    check = h[h.um.isin(["0.37", "3.33"])]
    if len(h) != 4 or len(check) != 2:
        raise ValueError("Missing conditions")
    ok = bool(
        usable
        and check.above.all()
        and h[["external", *["omit_" + j for j in IDS]]].gt(0).all().all()
        and check.weakest.gt(0).all()
    )
    summary = {
        "pass_expression": ok,
        "total_unique_in_lists": len(set().union(*reg.values())),
        "offered_by": {k: v.index(HARMINE) + 1 for k, v in reg.items() if HARMINE in v},
        "exposures": [
            {"nominal_um": k, "measured": len(v), "hits": int((v > threshold).sum())}
            for k, v in scores.items()
        ],
    }
    print(summary)
    print(h.T.to_string())
    save(HERE / "harmine_result.json", summary, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.root, args.write)
