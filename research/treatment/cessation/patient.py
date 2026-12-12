"""Check the fixed drug response against human airway contrasts and later FEV1."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

import replication as rep
from cessation import paired
from smoke_inputs import HERE, directions, load_data, mapped, pp, save, validate

MECH = HERE.parent / "mechanisms"
PRIMARY = "CHEMBL1091644"
NBOOT = 5000
SEED = 731


def unit(x):
    y = np.array(x, dtype=float)
    y -= y.mean(axis=1, keepdims=True)
    n = np.linalg.norm(y, axis=1, keepdims=True)
    if not np.isfinite(n).all() or (n <= 1e-12).any():
        raise ValueError("Unresolved direction")
    return y / n


def acquired():
    sys.path.insert(0, str(MECH))
    from responses import average, opposition, raw

    meta, all_x = raw(True)
    m = meta["copd"]
    tests = pd.read_csv(MECH / "observed.csv", float_precision="round_trip").set_index(
        "key", verify_integrity=True
    )
    featured = tests[tests.supported].index
    if len(featured) != 7 or list(tests.index[tests.check_first]) != [PRIMARY]:
        raise ValueError("Recheck growth annotation")
    full, land = directions()
    if len(land) != 899 or not land.isin(all_x.columns).all():
        raise ValueError("Landmarks")
    profiles = {}
    direct = full.direct.reindex(all_x.columns).to_numpy()
    for k, count in [("target", 256), ("lower", 155), ("other", 233)]:
        v = average(all_x, m, tests.index, k)
        np.testing.assert_allclose(
            opposition(v, direct),
            tests["PC3" if k == "other" else k],
            atol=1e-12,
            equal_nan=True,
        )
        z = pd.DataFrame(v, index=tests.index, columns=all_x.columns).dropna()
        if len(z) != count:
            raise ValueError("Changed cohort")
        profiles[k] = z[land]
    ht = pd.read_csv(MECH / "forecast.csv", float_precision="round_trip")
    (threshold,) = ht.threshold[ht.fraction.eq(1)].unique()
    one = m[m.key.isin(featured) & m.use.isin(["target", "lower"])].copy()
    a = all_x.loc[one.sig_id]
    one["opposition"] = opposition(a.to_numpy(), direct)
    one["threshold"] = threshold
    one["pass"] = one.opposition.gt(threshold)
    if not np.isfinite(one.opposition).all() or set(one.key) != set(featured):
        raise ValueError("Missing signals")
    frame = one[
        [
            "key",
            "use",
            "sig_id",
            "pert_dose",
            "nsample",
            "opposition",
            "threshold",
            "pass",
        ]
    ].sort_values(["key", "use", "sig_id"])
    agreements = []
    from itertools import combinations

    for key, group in one.groupby("key"):
        for u, v in combinations(group.itertuples(), 2):
            z = unit(all_x.loc[[u.sig_id, v.sig_id]].values)
            agreements.append(
                {
                    "key": key,
                    "left": u.sig_id,
                    "right": v.sig_id,
                    "first": u.use,
                    "second": v.use,
                    "cosine": z[0] @ z[1],
                }
            )
    controls = -full.loc[land, ["direct", "separate", "empirical"]].T
    return tests, profiles, frame, pd.DataFrame(agreements), controls


def groups(data):
    validate(data, rep.OTHER)
    (orig, x), new = rep.same_study(data)
    panels = {
        "small_current": rep.small_current(data),
        "small_former": rep.small_former(data),
    }
    key = rep.symbols(data, panels, False)
    batches = [("followup", orig, x), ("excluded", *new)]
    for study, (m, v, probe) in panels.items():
        scale = np.log2(v.clip(lower=1)) if study == "small_current" else v
        y = mapped(scale, probe.map(key))
        batches.extend([(study, m, y), (study + "_rank", m, y.rank(axis=1, pct=True))])
    n, a = load_data(data)["nasal"]
    change = paired(n, a, "average")
    if len(change) != 8:
        raise ValueError("Quitting cohort")
    yield "quitting", "paired", change, None
    for study, m, y in batches:
        if not m.index.equals(y.index) or not y.index.is_unique:
            raise ValueError("Misaligned people")
        for level, status in [(0, "former"), (1, "current")]:
            # Never smokers are coded 0 in the current-smoker panel, which has no former group.
            if (study.startswith("small_former") and level == 1) or (
                study.startswith("small_current") and level == 0
            ):
                continue
            part = m.current.eq(level)
            if not part.any() or set(m.loc[part, "copd"]) != {0, 1}:
                raise ValueError("Missing smoking stratum")
            yield study, status, y.loc[part & m.copd.eq(0)], y.loc[part & m.copd.eq(1)]


def weights(n, m, reps=NBOOT):
    # Each row maps whole participants to one mean change. A pair is already a change.
    if n < 2 or m == 1 or m < 0:
        raise ValueError("Too few people")
    rng = np.random.default_rng(SEED)

    def sample(k):
        return rng.multinomial(k, np.full(k, 1 / k), size=reps) / k

    def original(k):
        return np.ones((1, k)) / k

    def omit(k):
        return (1 - np.eye(k)) / (k - 1)

    if not m:
        return np.vstack([original(n), omit(n), sample(n)])
    old = np.hstack([original(n), -original(m)])
    leave = np.vstack(
        [
            np.hstack([omit(n), -np.repeat(original(m), n, axis=0)]),
            np.hstack([np.repeat(original(n), m, axis=0), -omit(m)]),
        ]
    )
    return np.vstack([old, leave, np.hstack([sample(n), -sample(m)])])


def records(key, n, amount, traits, table, selected):
    out = []
    for j, name in enumerate(key):
        if name not in selected:
            continue
        z = table[:, j]
        rest = np.delete(table[0], j)
        lo, hi = np.quantile(z[amount + 1 :], [0.025, 0.975])
        out.append(
            dict(
                **traits,
                key=name,
                genes=n,
                reference=len(rest),
                fraction_positive=(rest > 0).mean(),
                percentile=(rest <= z[0]).mean(),
                cosine=z[0],
                lo=lo,
                hi=hi,
                leave_min=z[1 : amount + 1].min(),
                leave_max=z[1 : amount + 1].max(),
            )
        )
    return out


def compare_people(data, profiles, tests):
    summaries = []
    selected = tests.index[tests.supported]
    for study, status, pos, neg in groups(data):
        n = len(pos)
        m = len(neg) if neg is not None else 0
        if (neg is None) != (study == "quitting") or (not m and study != "quitting"):
            raise ValueError("Empty diagnosis stratum")
        if neg is not None and len(pos.index.intersection(neg.index)):
            raise ValueError("Overlapping groups")
        common = profiles["target"].columns.intersection(pos.columns)
        if len(common) < 500:
            raise ValueError("Insufficient landmarks")
        people = (pd.concat([pos, neg]) if m else pos)[common]
        contrasts = unit(weights(n, m) @ people.values)
        pc = profiles["other"].loc[:, common]
        for dose in ["target", "lower"]:
            q = profiles[dose][common]
            info = {
                "study": study,
                "exposure": status,
                "n_reference_or_pairs": n,
                "n_COPD": m,
                "level": dose,
            }
            z = unit(q.values)
            score = contrasts @ z.T
            summaries += records(
                q.index,
                len(common),
                n + m,
                dict(**info, projection="direct"),
                score,
                selected,
            )
            idx = q.index.intersection(pc.index)
            base = unit(q.loc[idx].values)
            adj = unit(pc.loc[idx].values)
            cleaned = base - (base * adj).sum(1, keepdims=True) * adj
            valid = np.linalg.norm(cleaned, axis=1) > 1e-10
            residual = unit(cleaned[valid])
            summaries += records(
                idx[valid],
                len(common),
                n + m,
                dict(**info, projection="PC3 residual"),
                contrasts @ residual.T,
                selected,
            )
    t = pd.DataFrame(summaries)
    first = pd.read_csv(HERE / "contexts.csv", float_precision="round_trip").set_index(
        "key"
    )
    for study, status, k in [
        ("quitting", "paired", "align_quitting"),
        ("followup", "current", "oppose_copd_current"),
        ("followup", "former", "oppose_copd_former"),
    ]:
        r = t.loc[
            (t.study == study)
            & (t.exposure == status)
            & (t.level == "target")
            & (t.projection == "direct")
        ].set_index("key")
        if len(r) != 7:
            raise ValueError("Incomplete replication")
        np.testing.assert_allclose(r.cosine, first.loc[r.index, k], rtol=0, atol=1e-10)
    return t


def controls(c, adjust):
    if not adjust:
        return np.ones((len(c), 1))
    t = c[["age", "male", "current", "pack_years", "fev1_pct", "copd"]].to_numpy(
        float, copy=True
    )
    missing = np.isnan(t[:, 3])
    t[missing, 3] = np.nanmedian(t[:, 3])
    t = np.column_stack([t, missing])
    if not np.isfinite(t).all():
        raise ValueError("Missing covariate")
    t = t[:, np.ptp(t, axis=0) > 0]
    t = (t - t.mean(0)) / t.std(0)
    x = np.column_stack([np.ones(len(c)), t])
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError("Rank deficient controls")
    return x


def coefficients(z, y, c, adjust, interval=True):
    """One exposure per regression. Project out nuisance columns for all drugs together."""
    a = controls(c, adjust)
    if (
        len(y) != len(a)
        or z.shape[0] != len(y)
        or not np.isfinite(z).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Unaligned panel")
    if (np.std(z, axis=0) < 1e-12).any():
        raise ValueError("Constant score")
    x = (z - z.mean(0)) / z.std(axis=0, ddof=1)
    q = np.linalg.qr(a, mode="reduced")[0]
    v = x - q @ (q.T @ x)
    w = y - q @ (q.T @ y)
    xx = (v * v).sum(0)
    if (xx < 1e-10).any():
        raise ValueError("Nonidentifiable coefficient")
    beta = v.T @ w / xx
    if not interval:
        return beta
    h = (q * q).sum(1)[:, None] + v * v / xx
    if (h >= 1 - 1e-10).any():
        raise ValueError("Singular HC3 estimate")
    residual = w[:, None] - v * beta
    se = np.linalg.norm(v * residual / (1 - h), axis=0) / xx
    delta = tdist.ppf(0.975, len(y) - a.shape[1] - 1) * se
    return beta, beta - delta, beta + delta


def slopes(data, profiles, tests, anchors):
    x, c, y, _, _ = pp.load(data)
    copd = c.copd.eq(1)
    panels = {
        "COPD": copd,
        "all": c.copd.notna(),
        "no COPD": ~copd,
        "COPD current": copd & c.current.eq(1),
        "COPD former": copd & c.current.eq(0),
    }
    out = []
    for dose, v in [
        ("target", profiles["target"]),
        ("lower", profiles["lower"]),
        ("calibration", anchors),
    ]:
        common = v.columns.intersection(x.columns)
        if len(common) != 883:
            raise ValueError("Unexpected longitudinal panel")
        score = x[common].to_numpy() @ unit(v[common].to_numpy()).T
        for group, mask in panels.items():
            z = score[mask]
            a = c.loc[mask].reset_index(drop=True)
            response = y[mask]
            for adjust in (
                [False, True] if group in ["COPD", "all", "no COPD"] else [False]
            ):
                b, lo, hi = coefficients(z, response, a, adjust)
                if adjust:
                    jack = []
                    for i in range(len(a)):
                        keep = np.arange(len(a)) != i
                        jack.append(
                            coefficients(
                                z[keep], response[keep], a.loc[keep], True, False
                            )
                        )
                    left = np.min(jack, axis=0)
                    right = np.max(jack, axis=0)
                else:
                    left = right = np.full(len(b), np.nan)
                for i, key in enumerate(v.index):
                    other = np.delete(b, i)
                    cal = dose == "calibration"
                    out.append(
                        {
                            "level": dose,
                            "key": key,
                            "name": key if cal else tests.at[key, "name"],
                            "featured": not cal and tests.at[key, "supported"],
                            "group": group,
                            "adjusted": adjust,
                            "people": len(a),
                            "genes": len(common),
                            "ml_year": b[i],
                            "lo": lo[i],
                            "hi": hi[i],
                            "leave_min": left[i],
                            "leave_max": right[i],
                            "ref_p90": np.nan if cal else np.quantile(other, 0.9),
                            "percentile": np.nan if cal else (other <= b[i]).mean(),
                        }
                    )
    return pd.DataFrame(out)


def verdict(tests, plate, t, g):
    result = []
    for key in tests.index[tests.supported]:
        u = t.loc[
            (t.key == key)
            & t.study.isin(["excluded", "small_current", "small_former"])
            & (t.projection == "direct")
        ]
        j = g.loc[(g.key == key) & (g.group == "COPD") & g.adjusted]
        if len(u) != 8 or len(j) != 2:
            raise ValueError("Incomplete adjudication")
        a = plate.loc[plate.key == key]
        if set(a.use) != {"target", "lower"}:
            raise ValueError("Plate missing")
        score = {
            "all_signatures": bool(a["pass"].all()),
            "positive_external": int(u.cosine.gt(0).sum()),
            "external_consistent": bool(u.cosine.gt(0).all()),
            "lower_bound": bool(j.lo.gt(0).all()),
            "stable_sign": bool(j.leave_min.gt(0).all()),
            "above_reference": bool(j.ml_year.gt(j.ref_p90).all()),
        }
        result.append(
            dict(
                key=key,
                name=tests.at[key, "name"],
                primary=key == PRIMARY,
                **score,
                supports_followup=all(score.values()),
            )
        )
    return pd.DataFrame(result)


def main(data, write):
    tests, profiles, plate, pairs, cal = acquired()
    print(plate[plate.key == PRIMARY].round(4).to_string(index=False))
    save("signatures.csv", plate, write)
    save("agreement.csv", pairs, write)
    t = compare_people(data, profiles, tests)
    print(
        t.loc[(t.key == PRIMARY) & (t.projection == "direct")]
        .round(4)
        .to_string(index=False)
    )
    save("donors.csv", t, write)
    g = slopes(data, profiles, tests, cal)
    save("associations.csv", g, write)
    save("clinical.csv", g[g.featured | (g.level == "calibration")], write)
    print(g.loc[(g.key == PRIMARY) & g.adjusted].round(3).to_string(index=False))
    verdicts = verdict(tests, plate, t, g)
    print(verdicts.to_string(index=False))
    save("adjudication.csv", verdicts, write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    main(args.data, args.write)
