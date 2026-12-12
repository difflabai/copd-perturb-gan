"""Open the registered A549 experiment at the new IL-13 direction."""

import argparse
import json

import h5py
import numpy as np
import pandas as pd

# isort: off
import decision as d
from airway_input import CORE, HERE, ROUND, save
from enrol import CACHE, MATRIX
from responses import average, opposition, partitions, raw, select, verify
from forecast import FULL, tensor_digest
from preferences import ALL
import growth
# isort: on

FILE = CACHE / "hsp90-extra.npz"


def locked():
    reg = json.loads((ROUND / "picks.json").read_text())
    labels = pd.read_csv(HERE / "rank.csv", float_precision="round_trip").set_index(
        "key", verify_integrity=True
    )
    if len(labels) != 260 or set(labels.index[~labels.prior_test]) != d.TARGETS - set(
        labels.index[labels.prior_test]
    ):
        raise ValueError("Bad panel")
    track = pd.read_csv(
        HERE / "predictions.csv", float_precision="round_trip"
    ).set_index("method", verify_integrity=True)
    (cut,) = track.cutoff.unique()
    if set(track.index) != set(FULL) or not set(FULL) <= set(reg) or len(reg) < 30:
        raise ValueError("Unregistered methods")
    if not all(
        len(p) == len(set(p)) == 10 and set(p) <= set(labels.index)
        for p in reg.values()
    ):
        raise ValueError("Picks")
    with np.load(CACHE / "inflamed.npz", allow_pickle=False) as f:
        predicted = {k: f[k] for k in FULL}
        if any(tensor_digest(u) != track.at[k, "hash"] for k, u in predicted.items()):
            raise ValueError("Forecast mismatch")
    for k in FULL:
        a = labels.reset_index().sort_values([k, "key"], ascending=[False, True])
        if reg[k] != a.key.iloc[:10].tolist():
            raise ValueError("Fixed picks")
    return reg, labels, predicted, cut


def extra(want, cols, rebuild=False):
    if rebuild:
        verify(MATRIX)
        with h5py.File(MATRIX, "r") as h:
            ids = pd.Index(h["0/META/COL/id"][:].astype(str).ravel())
            genes = pd.Index(h["0/META/ROW/id"][:].astype(str).ravel())
            pos = ids.get_indexer(want)
            idx = genes.get_indexer(cols)
            if min(pos) < 0 or min(idx) < 0 or len(set(want)) != len(want):
                raise ValueError("Missing signatures")
            order = np.argsort(pos)
            z = select(h["0/DATA/0/matrix"], pos[order])[:, idx]
        np.savez_compressed(
            FILE,
            ids=np.asarray(want, dtype=str),
            genes=np.asarray(cols, dtype=str),
            values=z[np.argsort(order)],
        )
    with np.load(FILE, allow_pickle=False) as f:
        np.testing.assert_array_equal(f["ids"], want)
        np.testing.assert_array_equal(f["genes"], cols)
        data = pd.DataFrame(f["values"].astype(float), index=want, columns=cols)
    return data


def observed(labels, rebuild, write):
    # Only four additional drugs. No held RNA was needed for the fitted rule.
    held, a = raw(True)
    train, b = raw(False)
    t = partitions()["copd"]
    base = t[t.key.isin(labels.index)].copy()
    new = base.loc[~base.test & base.use.ne("target")].copy()
    if not set(new.key) <= d.TARGETS or set(new.sig_id) & (
        set(held["copd"].sig_id) | set(train["copd"].sig_id)
    ):
        raise ValueError("Unanticipated measurement")
    want = sorted(new.sig_id)
    c = extra(want, a.columns, rebuild)
    save(
        HERE / "extra.json",
        {"signatures": len(want), "hash": tensor_digest(c.values)},
        write,
    )
    data = pd.concat([a, b, c], verify_integrity=True)
    arrays = {}
    for which in ["target", "lower", "other"]:
        z = average(data, base, labels.index, which)
        arrays[which] = pd.DataFrame(z, index=labels.index, columns=a.columns)
    if not np.isfinite(arrays["target"]).all().all():
        raise ValueError("Unresolved high concentration")
    return arrays


def ordering(pool, w):
    base = pool.x @ w[:-1]
    similarity = np.zeros(len(base))
    out = []
    for _ in range(len(base)):
        x = int(np.argmax(base + w[-1] * similarity))
        out.append(pool.key[x])
        similarity = np.maximum(similarity, pool.fp[x])
        base[x] = -np.inf
    if len(set(out)) != len(base):
        raise ValueError("Duplicate ranks")
    return out


def recompute(reg, labels):
    z, _parts, y, axis, data = d.setup()
    p, q, _ = d.final_pool(z, y, axis, data)
    pd.testing.assert_frame_equal(
        q.set_index("key"), labels, check_exact=True, check_dtype=False
    )
    table = pd.read_csv(HERE / "weights.csv", float_precision="round_trip").set_index(
        ["seed", "method"], verify_integrity=True
    )
    names = {
        k: labels.reset_index()
        .sort_values([k, "key"], ascending=[False, True])
        .key.to_list()
        for k in FULL
    }
    for (seed, method), row in table.iterrows():
        w = row[list(ALL)].to_numpy(dtype=float)
        names[d.label(method, seed)] = ordering(p, w)
        if method == d.PRIMARY:
            names[d.label(d.NO, seed)] = ordering(p.version("zero"), w)
            names[d.label(d.SWAP, seed)] = ordering(p.version("observed"), w)
    if {k: a[:10] for k, a in names.items()} != reg:
        raise ValueError("Ranking mismatch")
    return names


def growth_flags(index):
    x = growth.matrix()
    links = pd.read_csv(CORE / "viability_links.csv", keep_default_na=False)
    return growth.summarize(x, links.loc[links.key.isin(index)], index, True)


def status(labels, arrays, cut):
    x = pd.read_csv(
        HERE / "challenge.csv",
        keep_default_na=False,
        na_values=[""],
        float_precision="round_trip",
    )
    np.testing.assert_array_equal(x.gene, arrays["target"].columns)
    t = labels[["name", "family", "prior_test"]].copy()
    t["HSP90"] = t.index.isin(d.TARGETS)
    for k, z in arrays.items():
        t[k] = opposition(z.to_numpy(), x.il13_minus_vehicle.to_numpy())
    t["hit"] = t.target.gt(cut)
    t["supported"] = t.hit & t.lower.gt(cut)
    t = t.join(growth_flags(labels.index))
    t["check_first"] = t.supported & t.growth.eq("clear")
    return t


def outcomes(t, names, write):
    archive = []
    summary = []
    for cohort, mask in [
        ("expanded", np.ones(len(t), dtype=bool)),
        ("original", t.prior_test),
    ]:
        h = t.loc[mask]
        hd = h[h.hit]
        summary.append(
            {
                "cohort": cohort,
                "parents": len(h),
                "families": h.family.nunique(),
                "hits": len(hd),
                "lower_known": h.lower.notna().sum(),
                "both": h.supported.sum(),
                "checked": h.check_first.sum(),
                "hit_warnings": hd.growth.eq("warning").sum(),
                "hit_unknown": hd.growth.eq("unknown").sum(),
            }
        )
        for name, order in names.items():
            visible = [k for k in order if k in h.index]
            q = h.loc[visible[:10]]
            hit = q[q.hit]
            archive.append(
                dict(
                    cohort=cohort,
                    method=name,
                    hits=len(hit),
                    expected=10 * h.hit.mean(),
                    families=q.family.nunique(),
                    hsp90=q.HSP90.sum(),
                    lower=q.supported.sum(),
                    growth_unknown=hit.growth.eq("unknown").sum(),
                    warned=hit.growth.eq("warning").sum(),
                    both_clear=hit.check_first.sum(),
                    mean=q.target.mean(),
                    hit_ids=" ".join(hit.index),
                    **{
                        k: visible.index(k) + 1 if k in visible else None
                        for k in sorted(d.TARGETS)
                    },
                )
            )
    prog = pd.DataFrame(archive)
    save(HERE / "yield.csv", prog, write)
    save(HERE / "screen.csv", pd.DataFrame(summary), write)
    ss = prog[prog.cohort == "expanded"].set_index("method", verify_integrity=True)

    def gain(seed):
        contenders = [d.label(k, seed) if k in d.OTHERS else k for k in d.BENCH]
        return int(
            ss.at[d.label(d.PRIMARY, seed), "hits"] - ss.loc[contenders, "hits"].max()
        )

    diff, second = gain(22), gain(251)
    save(
        HERE / "search_result.json",
        {"margin": diff, "second_seed": second, "pass": diff >= 2 and second > 0},
        write,
    )
    print(pd.DataFrame(summary).to_string(index=False))
    print(
        ss.loc[
            [d.PRIMARY, d.label(d.PRIMARY, 251), *d.BENCH],
            ["hits", "lower", "both_clear", d.GEL, *d.PAIR],
        ].to_string()
    )


def main(rebuild, write):
    reg, labels, _forecast, cut = locked()
    names = recompute(reg, labels)
    measured = observed(labels, rebuild, write)
    t = status(labels, measured, cut)
    save(HERE / "observed.csv", t.reset_index(), write)
    result = pd.DataFrame({"id": t.index, "outcome": np.where(t.hit, "pass", "fail")})
    save(ROUND / "outcomes.csv", result, write)
    save(
        HERE / "hits.csv",
        t[t.hit]
        .reset_index()
        .sort_values(["check_first", "supported", "target"], ascending=False),
        write,
    )
    print(
        t[t.HSP90 | t.check_first][["name", "target", "lower", "growth", "check_first"]]
        .round(3)
        .to_string()
    )
    outcomes(t, names, write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", action="store_true")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    main(args.source, args.write)
