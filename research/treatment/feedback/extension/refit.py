"""Refit the RNA kernels after removing all chemicals related to any assay entry."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
# isort: off
from membership import (
    BASE,
    DRUG_SCREEN,
    TASKS,
    component_labels,
    directory,
    loaded,
    read,
    save,
)
from fitness import BASIC, COLS
from forecast import MEAN, chemical, language, predict, threshold, bits_kernel
from preferences import coordinates
from responses import average, opposition, raw, score_dir
from xfer_assay import features, representations, table


def inventory():
    data = read(HERE.parent / "membership.csv")
    for d in TASKS:
        q = data.loc[data.study.eq(d)]
        if set(q.group[~q.use]) & set(data.loc[data.use, "group"]):
            raise ValueError("Overlap between the two cohorts")
    return data


def home(d):
    return directory(d) / "extension"


def purge(data):
    roots = read(BASE / "linkage.csv")
    roots = roots[roots.parent.ne("")].reset_index(drop=True)
    tau = read(
        DRUG_SCREEN / "results/held_out_predictions.csv", usecols=["parent"]
    ).parent
    families = component_labels(
        pd.concat([roots.parent, tau, data.parent], ignore_index=True)
    )
    panel = families[-len(data) :]
    np.testing.assert_array_equal(
        data.group, data.groupby(panel).inchi.transform("min")
    )
    np.testing.assert_array_equal(
        data.tau, np.isin(panel, families[len(roots) : len(roots) + len(tau)])
    )
    return pd.Series(np.isin(families[: len(roots)], panel), index=roots.key)


def inference(d, rows, excluded, info, x, write):
    q = table(d).set_index("key", verify_integrity=True).loc[rows.key].reset_index()
    np.testing.assert_array_equal(q.id, rows.id)
    np.testing.assert_array_equal(q.inchi, rows.inchi)
    enc, meta = features(q)
    np.testing.assert_array_equal(meta.tau_parent, rows.parent)
    if meta.unknown.any() or (meta.tau_train & ~rows.tau).any():
        raise ValueError("Encoder coverage")
    enc.update(representations(d, q))
    t = loaded(d)
    active = ~t.test & ~excluded.loc[t.key].to_numpy()
    train = np.flatnonzero(active)
    if active.sum() < 10 or info.test.any() or set(info.use) != {"target"}:
        raise ValueError("Wrong split")
    y = average(x, info, t.key, "target")
    if not np.isnan(y[t.test]).all() or not np.isfinite(y[train]).all():
        raise ValueError("Reserved RNA or absent measurement")
    data = chemical(d, t) | language(d, t)
    if set(enc) != set(data):
        raise ValueError("Feature mismatch")
    for key, z in enc.items():
        data[key] = np.concatenate([data[key], z], axis=int(key == "assay"))
    a = t[["key", "name", "smiles", "family"]]
    b = q[["key", "name", "smiles"]].assign(family="query:" + rows.group)
    joint = pd.concat([a, b], ignore_index=True)
    test = np.arange(len(t), len(joint))
    y = y[train]
    direction = score_dir(d, x.columns)
    support = opposition(y, direction)
    cut = threshold(support)
    pred = predict(data, joint, train, test, y)
    scores = {k: opposition(v, direction) for k, v in pred.items()}
    sim = bits_kernel(data["fingerprint"])
    coords = coordinates(
        scores, scores[MEAN][:, None], sim[np.ix_(test, train)], support, cut
    )
    coords[:, -1] = rows.early
    if not np.isfinite(coords).all():
        raise ValueError("Missing coordinates")
    result = rows[["id", "inchi", "study", "group", "use", "tau"]].copy()
    result["previous_assay_exact"] = meta.tau_train
    result["prompt_um"] = q.um
    for k in [MEAN, *BASIC]:
        result[k] = scores[k]
    result[COLS] = coords
    save(home(d) / "signals.csv.gz", result, write)
    save(
        home(d) / "training.csv",
        t.loc[~t.test, ["key", "family"]].assign(used=active[~t.test]),
        write,
    )
    return {
        "study": d,
        "development": int((~t.test).sum()),
        "retained": len(train),
        "cutoff": cut,
        "original": int(rows.use.sum()),
        "additional": int((~rows.use).sum()),
        "outside_assay": int((~rows.use & ~rows.tau).sum()),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = inventory()
    excluded = purge(data)
    info, x = raw(False)
    out = []
    for d in TASKS:
        out.append(
            inference(
                d,
                data[data.study.eq(d)].reset_index(drop=True),
                excluded,
                info[d],
                x,
                args.write,
            )
        )
        print(out[-1], flush=True)
    save(HERE / "retraining.csv", pd.DataFrame(out), args.write)
