"""Compare public 24-hour A549 archives without pooling platforms or counting cells as repeats."""

import argparse

import numpy as np
import pandas as pd

from common import CELL, OPEN, emit, inputs, read, select


def project(x, v):
    x = x - x.mean(axis=1, keepdims=True)
    v = v - v.mean()
    return -x @ v / (np.linalg.norm(x, axis=1) * np.linalg.norm(v))


def sciplex():
    s = read("../levels/replicates.csv")
    s = s[s.line.eq(CELL)]
    m = read("../levels/plates.csv").set_index("group")
    a = read("../levels/counts.csv.gz").set_index("group")
    materials = read("../levels/materials.csv")
    ok = materials[materials.reason.eq("matched")]
    axes = read("../repurpose/contrasts.csv.gz").set_index("gene")
    assert (
        m.index.equals(a.index) and (a.human_total >= a.iloc[:, 1:].sum(axis=1)).all()
    )
    use = m[m.key.ne("control") & m.cell_line.eq(CELL) & m.cells.ge(20)].copy()
    controls = m.loc[use.vehicle]
    assert (
        controls.key.eq("control").all()
        and (controls.plate.to_numpy() == use.plate.to_numpy()).all()
    )
    use = use[controls.cells.to_numpy() >= 20]
    use = use[use.groupby(["key", "level"]).replicate.transform("nunique") == 2]
    assert set(use.key) <= set(ok.key)
    for col in ("direct", "separate"):
        labs = pd.to_numeric(axes[col], errors="coerce").reindex(a.columns[1:]).dropna()
        assert len(labs) >= 800
        log = np.log2(
            1 + 1e6 * a[labs.index].to_numpy() / a.human_total.to_numpy()[:, None]
        )
        v = log[use.index] - log[use.vehicle]
        use[col] = project(v, labs.to_numpy())
        # Recenter on other treatments on the same plate, for sensitivity only.
        centered = v.copy()
        for ids in use.groupby("plate").indices.values():
            centered[ids] -= np.median(v[ids], axis=0)
        use[col + "_center"] = project(centered, labs.to_numpy())
    ordered = use.sort_values(["key", "level", "replicate"])
    old = s.sort_values(["key", "level"])
    np.testing.assert_allclose(
        ordered.direct.to_numpy(),
        old[["score1", "score2"]].to_numpy().ravel(),
        atol=1e-10,
    )
    np.testing.assert_array_equal(
        ordered.plate, old[["plate1", "plate2"]].to_numpy().ravel()
    )
    return ordered.rename(columns={"level": "dose", "perturbation": "form"}).assign(
        source="sci-Plex", strict=True
    )


def archive():
    t = read("../tahoe/readings.csv")
    t = t[t.eligible.eq(1)].copy()
    t["strict"] = t.identity.eq("full in both")
    t["source"] = "Tahoe"
    t["form"] = t.drug
    t["plate"] = t.plate.astype(int).astype(str)
    fields = [
        "key",
        "source",
        "form",
        "strict",
        "dose",
        "plate",
        "direct",
        "separate",
        "direct_center",
        "separate_center",
    ]
    z = pd.concat([t[fields], sciplex()[fields]], ignore_index=True)
    assert not z.duplicated(["key", "source", "dose", "plate", "form"]).any()
    assert z.direct.notna().all()
    z["favor"] = z.direct.gt(0) & z.separate.gt(0)
    z["center"] = z.direct_center.gt(0) & z.separate_center.gt(0)
    return z


def external(raw, strict):
    b = raw[raw.strict | ~np.bool_(strict)]
    cols = ["key", "source", "form", "dose"]
    g = (
        b.groupby(cols)
        .agg(
            total=("plate", "nunique"),
            strict=("strict", "all"),
            favor=("favor", "all"),
            center=("center", "all"),
            sign=("direct", "min"),
            pg_sign=("separate", "min"),
        )
        .reset_index()
    )
    return g.sort_values(
        ["key", "dose", "total", "form"], ascending=[True, True, False, True]
    ).drop_duplicates(["key", "source", "dose"])


def transport(b, y):
    # Same drug. Match each independently measured level to one original reading.
    r = b.merge(
        y[y.total.ge(2)][
            [
                "key",
                "name",
                "dose",
                "total",
                "favor",
                "center",
                "within",
                "strong",
                "sign",
                "pg_sign",
            ]
        ],
        on="key",
        suffixes=("", "_old"),
    )
    r["fold"] = np.maximum(r.dose / r.dose_old, r.dose_old / r.dose)
    r = (
        r[r.fold.le(1.25)]
        .sort_values(["fold", "total_old", "dose_old"], ascending=[True, False, True])
        .drop_duplicates(["key", "source", "dose"])
    )
    r["exact"] = r.dose.eq(r.dose_old)
    return r


def confusion(z):
    rows = []
    for src, x in z.groupby("source"):
        for rule, mask in [("nearest", x.fold.le(1.25)), ("exact", x.exact)]:
            for min_plates in [1, 2]:
                a = x[mask & x.total.ge(min_plates)]
                for k in ["favor", "center"]:
                    left = a[k]
                    right = a[k + "_old"]
                    rows.append(
                        {
                            "source": src,
                            "rule": rule,
                            "plates": min_plates,
                            "view": k,
                            "drugs": a.key.nunique(),
                            "comparisons": len(a),
                            "in_range": int(a.within.sum()),
                            "both": int((left & right).sum()),
                            "only_other": int((left & ~right).sum()),
                            "only_original": int((~left & right).sum()),
                            "neither": int((~left & ~right).sum()),
                            "agreement": (left == right).mean(),
                            "always_no": (~right).mean(),
                        }
                    )
    return pd.DataFrame(rows)


def pairs(c, y, raw):
    orig = y.assign(source="LINCS", form="original", strict=True)
    out = []
    for strict in [False, True]:
        b = external(raw, strict)
        for required in [1, 2]:
            all_data = pd.concat([orig[b.columns], b], ignore_index=True)
            candidates = all_data[all_data.total.ge(required)].copy()
            candidates["not_first"] = candidates.source.ne("LINCS")
            candidates = candidates.sort_values(
                ["dose", "total", "not_first", "source", "form"],
                ascending=[False, False, True, True, True],
            )
            groups = {k: list(x.itertuples()) for k, x in candidates.groupby("key")}
            for r in c[
                c.gap.ne("material") & c.result.eq(OPEN) & c.cap.gt(0)
            ].itertuples():
                g = groups.get(r.key, [])
                for rule, cap in [("lower", r.cap), ("upper", r.upper)]:
                    orig_pair = select([v for v in g if v.source == "LINCS"], cap)
                    solo = [
                        s
                        for s in ["LINCS", "sci-Plex", "Tahoe"]
                        if len(select([v for v in g if v.source == s], cap)) == 2
                    ]
                    result = select(g, cap)
                    also = len(result) == 2
                    info = {
                        "key": r.key,
                        "name": r.name,
                        "plates": required,
                        "strict": strict,
                        "rule": rule,
                        "cap": cap,
                        "original": len(orig_pair),
                        "solo": " | ".join(solo),
                        "single_archive": bool(solo),
                        "usable": len(result),
                        "new": also and not solo,
                        "paired": also and all(v.favor for v in result),
                        "adjusted": also and all(v.center for v in result),
                    }
                    for label, v in zip(["high", "low"], result, strict=False):
                        for k in [
                            "source",
                            "form",
                            "dose",
                            "total",
                            "sign",
                            "pg_sign",
                            "favor",
                            "center",
                        ]:
                            info[label + "_" + k] = getattr(v, k)
                    out.append(info)
    return pd.DataFrame(out)


def run(check):
    assert CELL == "A549"
    c, _, y = inputs()
    air = read("../clinical_overlap/directions.csv")
    test = air[air.cell.eq(CELL) & air.complete.eq(1) & air.key.ne("")].merge(
        c, on="key"
    )
    assert not (test.result.eq(OPEN) & test.level.le(test.cap)).any()
    z = archive()
    align = transport(external(z, False), y)
    table = pairs(c, y, z)
    for filename, df in [
        ("outside.csv", z),
        ("matches.csv", align),
        ("agreement.csv", confusion(align)),
        ("split.csv.gz", table),
        ("extra.csv", table[table.new]),
    ]:
        emit(filename, df, check)
    print(
        table[table.new & table.rule.eq("lower")][
            ["plates", "strict", "name", "high_source", "low_source", "paired"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
