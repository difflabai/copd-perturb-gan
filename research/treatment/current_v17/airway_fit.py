"""Fit readout-blind ParticleGAN controls using the verified mixed-label trainer."""

import argparse
from pathlib import Path

import numpy as np

import airway_data as a
import lung_fit as lf

FOLDER = a.OUT / "models"


def jobs():
    for g in range(len(a.GROUPS)):
        for n in range(a.FOLD):
            for size in a.SIZES:
                for seed in a.SEEDS:
                    yield g, n, size, seed


def path(g, n, size, seed):
    return FOLDER / f"air{g}-{n}-{size}-{seed}.npz"


def model(g, n, size, seed):
    manifest = a.manifest()
    name = f"air{g}-{n}-{size}"
    with np.load(path(g, n, size, seed), allow_pickle=False) as z:
        status = lf.verify(z, a.ARM, name, seed, manifest["training"][name])
        return status, {k: z[k] for k in z}


def run(folder, group, check):
    lf.eligible()
    manifest = a.manifest()
    FOLDER.mkdir(exist_ok=True, parents=True)
    for g, n, size, seed in jobs():
        if group is not None and g != group:
            continue
        out = path(g, n, size, seed)
        if out.exists() and not check:
            model(g, n, size, seed)
            continue
        payload = a.cache(folder, g)
        sp, *_ = a.build(payload, g, n, size)
        if sp.signature() != manifest["training"][sp.name]:
            raise ValueError("Training order changed")
        t = lf.fit(sp, a.ARM, seed)
        status = lf.verify(t, a.ARM, sp.name, seed, sp.signature())
        if check:
            _, z = model(g, n, size, seed)
            if set(t) != set(z) or any(
                z[k].dtype != v.dtype
                or z[k].shape != v.shape
                or z[k].tobytes() != v.tobytes()
                for k, v in t.items()
            ):
                raise ValueError("Changed model")
        else:
            tmp = out.with_suffix(".tmp")
            with tmp.open("wb") as h:
                np.savez_compressed(h, **t)
            tmp.replace(out)
        print(sp.name, seed, status, flush=True)


def lock(check=True):
    lf.eligible()
    items = {}
    for args in jobs():
        f = path(*args)
        status, _ = model(*args)
        items[f.name] = {"status": status, "sha256": a.cd.stamp(f)}
    if {v.name for v in FOLDER.glob("*.npz")} != set(items):
        raise ValueError("Extra models")
    rec = {
        "version": lf.VERSION,
        "wheel": lf.WHEEL_SHA256,
        "arm": a.ARM,
        "inputs": a.cd.stamp(a.OUT / "inputs.json"),
        "script": a.cd.stamp(Path(__file__)),
        "models": items,
    }
    a.save("models.json", rec, check)
    if not all(v["status"] == "completed" for v in items.values()):
        raise ValueError("Not all fits completed")
    return len(items)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--group", type=int, choices=range(len(a.GROUPS)))
    p.add_argument("--check", action="store_true")
    p.add_argument("--lock", action="store_true")
    arg = p.parse_args()
    if arg.lock:
        print("Checked", lock(arg.check))
    else:
        run(arg.folder, arg.group, arg.check)
