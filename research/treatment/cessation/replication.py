"""Check bronchial selection and two small airway populations without refitting."""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from cessation import DISEASE, MAIN, axes, comparisons, pairs, project
from smoke_inputs import (
    HERE,
    annotation,
    directions,
    keyed,
    mapped,
    pp,
    read_matrix,
    save,
    training_smoke,
    validate,
)

OTHER = {
    "GSE56341_series_matrix.txt.gz": "cf4f11c49f57572cc2a94f4afde650071eab0efdafde30a6c185f19d24fa42bb",
    "GPL6244.annot.gz": "99ee70f87e02c75ff1c8dc57b6c40c0482c7ef2760e004301315ac34344ac6dc",
    "cessation/GSE11784_series_matrix.txt.gz": "19e63b3779000ad2a5c79457613fad2f866f74fa9bb7fed99de3e2cbba85a2ba",
    "cessation/GPL570.annot.gz": "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394",
    pp.GEO: pp.GEO_SHA,
}


def same_study(data):
    f, x = read_matrix(data / pp.GEO, 19793, 269)
    m = keyed(f["characteristics_ch1"])
    m.index = x.index
    m = m[m["used in analysis"] == "yes"].replace("NA", np.nan)
    if (
        len(m) != 238
        or not m["patient number"].is_unique
        or m["patient number"].isna().any()
    ):
        raise ValueError("Ambiguous visits")
    out = pd.DataFrame(index=m.index)
    for k, name in [
        ("age", "age (years)"),
        ("pack_years", "pack years"),
        ("fev1_pct", "fev1%"),
    ]:
        out[k] = pd.to_numeric(m[name])
    for k, name, a, b in [
        ("male", "Sex", "M", "F"),
        ("asthma", "history of asthma", "yes", "no"),
        ("copd", "copd", "yes", "no"),
        ("current", "smoking status", "current smoker (CS)", "ex-smoker (EX)"),
    ]:
        if not m[name].isin([a, b]).all():
            raise ValueError("Unknown characteristic")
        out[k] = (m[name] == a).astype(float)
    prior = m["change in fev1"].notna()
    new = out.loc[~prior]
    if new.groupby(["copd", "current"]).size().to_dict() != {
        (0, 0): 40,
        (0, 1): 26,
        (1, 0): 24,
        (1, 1): 14,
    } or set(m.loc[prior, "patient number"]) & set(m.loc[~prior, "patient number"]):
        raise ValueError("Follow-up split")
    return [
        (out.loc[ix], mapped(x.loc[out.index[ix]], pp.symbols(None)))
        for ix in [prior, ~prior]
    ]


def small_former(data):
    f, x = read_matrix(data / "GSE56341_series_matrix.txt.gz", 32321, 22)
    x.columns = x.columns.astype(str)
    m = keyed(f["characteristics_ch1"])
    m.index = x.index
    title = f["title"][0]
    if (
        len(set(title)) != 22
        or not all(
            re.fullmatch(r"small_airway_bronch_(NORMAL|COPD)\d+", u) for u in title
        )
        or set(m["smoking status"]) != {"Former Smoker"}
        or set(m.gender) != {"F", "M"}
    ):
        raise ValueError("Former smoker metadata")
    a = pd.DataFrame(index=m.index)
    a["copd"] = [int("COPD" in t) for t in title]
    if a.copd.sum() != 8 or set(f["platform_id"][0]) != {"GPL6244"}:
        raise ValueError("Definition")
    a["age"] = pd.to_numeric(m.age)
    a["pack_years"] = pd.to_numeric(m.packyears)
    a["years_quit"] = pd.to_numeric(m.yearsquitsmking)
    a["male"] = m.gender.eq("M").astype(float)
    a["current"] = 0
    return a, x, annotation(data / "GPL6244.annot.gz")


def small_current(data):
    f, x = read_matrix(
        data / "cessation/GSE11784_series_matrix.txt.gz", 54675, 171, allow_empty=True
    )
    titles = pd.Series(f["title"][0], index=x.index)
    original = ~titles.str.startswith("DGM-")
    if (
        not (original == x.notna().all(axis=1)).all()
        or not x.loc[~original].isna().all().all()
        or original.sum() != 157
    ):
        raise ValueError("Mixed populations")
    if set(f["platform_id"][0]) != {"GPL570"}:
        raise ValueError("Wrong array")
    t = keyed(
        [
            [q for q, k in zip(row, original, strict=True) if k]
            for row in f["characteristics_ch1"]
        ]
    )
    t.index = x.index[original]
    title = titles.loc[original]
    parts = title.str.extract(
        r"^[sS]mall airways, (non-smoker|smoker|COPD) (\d+)(?:_\d+)?(, .*)?$"
    )
    if parts[[0, 1]].isna().any().any() or parts.duplicated([0, 1]).any():
        raise ValueError("Unclear sample labels")
    condition = t["smoking status"].str.extract(
        r"^(non-smoker|smoker|COPD)(?:, GOLD-(I{1,3}))?(?:,\s+([\d.]+) pack-years)?$"
    )
    if (
        not (parts[0] == condition[0]).all()
        or not (condition[1].notna() == condition[0].eq("COPD")).all()
        or condition[1].value_counts().to_dict() != {"I": 9, "II": 11, "III": 2}
        or not (condition[2].isna() == condition[0].eq("non-smoker")).all()
        or set(t.sex) != {"M", "F"}
    ):
        raise ValueError("Exposure mismatch")
    a = pd.DataFrame(index=t.index)
    a["copd"] = condition[0].eq("COPD").astype(int)
    a["current"] = condition[0].ne("non-smoker").astype(int)
    a["age"] = pd.to_numeric(t.age)
    a["pack_years"] = pd.to_numeric(condition[2])
    a["male"] = t.sex.eq("M").astype(float)
    a["tag"] = parts[2].notna()
    if a.groupby(["copd", "current"]).size().to_dict() != {
        (0, 0): 63,
        (0, 1): 72,
        (1, 1): 22,
    }:
        raise ValueError("Sample definitions")
    return a, x.loc[original], annotation(data / "cessation/GPL570.annot.gz")


def symbols(data, inputs, rebuild):
    file = "small_map.csv"
    prior = pp.symbols(None)
    existing = pd.read_csv(
        HERE / "extra_symbols.csv", index_col="probe", keep_default_na=False, dtype=str
    ).symbol
    broad = pd.concat([prior, existing])
    keys = (
        set()
        .union(*(set(values[2]) for values in inputs.values()))
        .difference(broad.index)
    )
    if rebuild:
        key = pp.symbols(data / pp.HGNC)
        extra = key[key.index.isin(keys)].rename_axis("probe").sort_index()
        save(file, extra.reset_index(), True)
    add = pd.read_csv(
        HERE / file, index_col="probe", keep_default_na=False, dtype=str
    ).symbol
    if not set(add.index) <= keys:
        raise ValueError("Unexpected symbols")
    result = pd.concat([broad, add])
    if not result.index.is_unique or not result.is_unique:
        raise ValueError("Duplicate genes")
    return result


def external(m, study):
    if study == "small_current":
        cov = m[["age", "male", "pack_years"]].to_numpy()
        use = m.current.eq(1)
        yield DISEASE[1], use & m.copd.eq(1), use & m.copd.eq(0), cov, True
        yield "smoking_healthy", use & m.copd.eq(0), ~use, cov[:, :2], True
    elif study == "small_former":
        cov = m[["age", "male", "pack_years", "years_quit"]].to_numpy()
        yield DISEASE[0], m.copd.eq(1), m.copd.eq(0), cov[:, :3], True
        yield "adjust_years_quit", m.copd.eq(1), m.copd.eq(0), cov, True
    else:
        for a, b, c, d, _ in pairs(m, "copd"):
            if a in DISEASE:
                yield a, b, c, d, False


def validate_order(m, x, w, study, frame):
    pred = project(x, w)
    old = pd.read_csv(HERE / "contrasts.csv").set_index(["comparison", "method"])
    for k, i, j, _, _ in external(m, study):
        for r in frame[frame.comparison == k].itertuples():
            a = pred.loc[i, r.method]
            b = pred.loc[j, r.method]
            u = mannwhitneyu(a, b).statistic
            np.testing.assert_allclose(u / (len(a) * len(b)), r.auc, atol=1e-13)
            if study == "original":
                np.testing.assert_allclose(
                    old.loc[(k, r.method), "auc"], r.auc, atol=1e-10
                )


def rule(v, g):
    primary = v[
        v.study.ne("original")
        & v.analysis.eq("primary")
        & v.comparison.isin(DISEASE)
        & v.method.eq(MAIN)
    ]
    if len(primary) != 4 or primary.duplicated(["comparison", "study"]).any():
        raise ValueError("Missing assessments")
    negative = primary[primary.comparison == DISEASE[1]]
    effects = g[
        g.study.ne("original")
        & g.analysis.eq("primary")
        & g.comparison.isin(DISEASE)
        & g.baseline.isin(["landmarks_direct", "landmarks_empirical"])
    ]
    if len(effects) != 8 or len(negative) != 2:
        raise ValueError("Missing controls")
    keeps = (
        (primary.auc >= 0.65) & (primary.low > 0.5) & (primary.adjust_all > 0)
    ).all()
    opposite = (
        (negative.auc < 0.5) & (negative.high < 0.5) & (negative.adjust_all < 0)
    ).all()
    return pd.DataFrame(
        [
            {
                "portable": keeps,
                "prefer_separate": keeps and effects.clear.all(),
                "negative_repeated": opposite,
            }
        ]
    )


def run(data, write, rebuild):
    validate(data, OTHER)
    (old, train), new = same_study(data)
    full, land = directions()
    smoke = training_smoke(train, old)
    panels = {"small_current": small_current(data), "small_former": small_former(data)}
    key = symbols(data, panels, rebuild)
    batches = [
        ("original", "primary", old, train),
        ("without_followup", "primary", *new),
    ]
    audit = []
    for study, (m, x, probe) in panels.items():
        real = pd.DataFrame(np.log2(x.clip(lower=1))) if study == "small_current" else x
        y = mapped(real, probe.map(key))
        if y.shape[1] < 5000:
            raise ValueError("Poor probe mapping")
        batches.extend(
            [(study, "primary", m, y), (study, "rank", m, y.rank(axis=1, pct=True))]
        )
        if study == "small_current":
            batches.append((study, "no_tag", m.loc[~m.tag], y.loc[~m.tag]))
        q = np.quantile(x.to_numpy(), [0, 0.05, 0.5, 0.95, 1])
        audit.append(
            {
                "study": study,
                "probes": x.shape[1],
                "genes": y.shape[1],
                "minimum": q[0],
                "p05": q[1],
                "median": q[2],
                "p95": q[3],
                "maximum": q[4],
            }
        )
    contrasts = []
    gains = []
    tables = []
    for study, test, m, x in batches:
        w = axes(x, smoke, full, land)
        v, g = comparisons(m, x, w, study, custom=external(m, study))
        validate_order(m, x, w, study, v)
        contrasts.append(v.assign(study=study, analysis=test))
        gains.append(g.assign(study=study, analysis=test))
        if test != "primary":
            continue
        for (case, current), sub in m.groupby(["copd", "current"]):
            r = {
                "study": study,
                "copd": int(case),
                "current": int(current),
                "people": len(sub),
                "age_median": sub.age.median(),
                "male": sub.male.sum(),
            }
            for field in ["pack_years", "years_quit", "fev1_pct"]:
                if field in sub and sub[field].notna().any():
                    r[field + "_median"] = sub[field].median()
                    r[field + "_known"] = sub[field].notna().sum()
            tables.append(r)
    v = pd.concat(contrasts, ignore_index=True)
    g = pd.concat(gains, ignore_index=True)
    dec = rule(v, g)
    for name, frame in [
        ("confirmation", v),
        ("paired_gain", g),
        ("confirmation_rule", dec),
        ("arrays", pd.DataFrame(audit)),
        ("subsets", pd.DataFrame(tables)),
    ]:
        save(name + ".csv", frame, write)
    print(v[v.method.eq(MAIN)].round(4).to_string(index=False))
    print(dec.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--rebuild", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.data, a.write, a.rebuild)
