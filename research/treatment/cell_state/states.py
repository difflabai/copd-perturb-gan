"""Replay both fitted models, then construct aggregate inputs on a common baseline."""

import argparse
import gzip
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch


def write_or_check(path, frame, write):
    data = frame.to_csv(index=True, float_format="%.12g").encode()
    if write:
        path.write_bytes(gzip.compress(data, mtime=0))
    else:
        assert gzip.decompress(path.read_bytes()) == data, path


def transfer(reference, states):
    names = states.index.intersection(reference.index).sort_values()
    values = np.sort(reference.loc[names].values)[::-1]
    profiles = {}
    for k in states:
        order = states.loc[names, k].sort_values(ascending=False, kind="stable").index
        profiles[k] = pd.Series(values, index=order).reindex(names)
    return pd.DataFrame(profiles)


def run(root, source, write):
    area = root.resolve() / "research/treatment"
    destination = area / "cell_state"
    sys.path.insert(0, str(area / "current_v17"))
    from reconstruct import (
        STEPS,
        class_means,
        coefficient,
        configuration,
        estimates,
        setups,
    )

    torch.set_num_threads(1)
    configuration()
    archive = pd.read_csv(
        area / "current_v17/recon_vectors.csv.gz",
        index_col="gene",
        keep_default_na=False,
    )
    cases = ["direct", "conditional", "separate"]
    ref = []
    shifts = {c: [] for c in cases}
    for space, x, z, mask, idx in setups(source):
        space.validate()
        all_x = x.to_numpy(float)
        assert x.columns.is_unique
        np.testing.assert_allclose(z[idx], space.coord, atol=1e-5, rtol=1e-5)
        np.testing.assert_array_equal(mask[idx], np.isin(space.donor, space.train))
        centers = class_means(
            all_x[idx][mask[idx]], space.labels[mask[idx]], space.donor[mask[idx]]
        )
        base = centers[0].mean().to_numpy()
        ref.append(pd.Series(base, index=x.columns))
        matrix = coefficient(z[mask], all_x[mask])
        for k, step, v, _ in estimates(space, matrix, all_x[idx]):
            if k in cases and step in (0, STEPS[-1]):
                saved = archive.loc[x.columns, space.name + "-" + k]
                np.testing.assert_allclose(v, saved, atol=1e-8, rtol=1e-6)
                if k == "direct":
                    np.testing.assert_allclose(
                        base + v, centers[1].mean().values, atol=1e-10
                    )
                shifts[k].append(saved)
    assert len(ref) >= 3 and all(len(v) == len(ref) for v in shifts.values())

    def mean(samples):
        frame = pd.concat(samples, axis=1)
        assert np.isfinite(frame.values).all()
        return frame.mean(axis=1)

    avg = mean(ref)
    states = pd.DataFrame(
        {"reference": avg, **{k: avg + mean(shifts[k]) for k in cases}}
    )
    if (area / "basal/cohort.py").exists():
        reference = pd.read_csv(area / "profiles.csv.gz", index_col="gene").mean(1)
        states = transfer(reference, states)
    states = states.clip(lower=0).sort_index().rename_axis("gene")
    assert states.gt(0).sum().min() >= 1000 and states.index.is_unique
    assert np.isfinite(states.to_numpy()).all()
    write_or_check(destination / "profiles.csv.gz", states, write)
    print(
        destination,
        len(ref),
        len(states),
        [
            (
                k,
                len(
                    set(states[k].nlargest(1000).index)
                    - set(states.reference.nlargest(1000).index)
                ),
            )
            for k in cases
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.root, a.data, a.write)
