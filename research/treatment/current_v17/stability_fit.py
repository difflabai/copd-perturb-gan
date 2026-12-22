"""Repeat the fixed COPD regression on distinct ParticleGAN starts."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from particlegan import GANTrainer, get_recipe, init
from torch import nn

from iteration_scope import local_imports, require_local

with local_imports():
    import molecule_predict as p
require_local(p, p.f, p.m, p.a)
f, m, a, s, HERE = p.f, p.m, p.a, p.s, p.f.HERE
PLAN = HERE / "FORECAST_STABILITY_PLAN.md"
P = HERE / "forecast_stability"
SEEDS = tuple(range(401, 409))
ARMS = ("molecule", "clinical", "rotated", "direct")
JOBS = tuple((arm, fold, seed) for seed in SEEDS for fold in range(4) for arm in ARMS)
STEPS = f.STEPS
SOURCE = (*f.SOURCE, Path(__file__), Path(p.__file__), p.LOCK, PLAN)


def setup(wheel):
    f.setup()
    a.release.audit(wheel)
    if (
        f.D != "copd"
        or m.K != 4
        or len(JOBS) != 128
        or tuple(a.SEEDS) != (22, 251)
        or not set(SEEDS).isdisjoint(a.SEEDS)
    ):
        raise ValueError("Wrong configuration")
    return p.locked()[0]


def new(seed, dim):
    if seed not in (*a.SEEDS, *SEEDS) or dim not in (2, 3):
        raise ValueError("Unexpected start")
    torch.random.default_generator.manual_seed(seed)
    if dim == 2:
        return a.model(seed, "v17")
    cfg = a.release.configuration()
    settings = cfg["variants"]["primary"].copy()
    sigma = settings.pop("prior_sigma")
    recipe = get_recipe(cfg["recipe"], **cfg["settings"], **settings)

    def make(n, k, i):
        block = nn.Sequential(
            nn.Linear(n, 96), nn.Tanh(), nn.Linear(96, 96), nn.Tanh(), nn.Linear(96, k)
        )
        return init.deterministic_orthogonal_(block, seed=i)

    return GANTrainer(
        recipe,
        make(recipe.z_dim, dim, seed),
        make(dim, 1, seed + 1),
        prior=recipe.make_prior(sigma=sigma),
        seed=seed,
        serial_backward=True,
    )


def proof(x, arm, fold, seed):
    if (arm, fold, seed) not in JOBS:
        raise ValueError("Unexpected job")
    train, held, b = f.inputs(x, arm, fold)
    meta = {
        "arm": arm,
        "fold": fold,
        "seed": seed,
        "version": a.release.RELEASE,
        "wheel": a.release.WHEEL_SHA256,
        "inputs": {str(r.relative_to(HERE.parent)): s.digest(r) for r in SOURCE},
        "training": sorted(train.trial),
        "test": sorted(held.trial),
        "drugs": train.key.nunique(),
        "sd": b["sd"].tolist(),
        "center": b["center"],
        "matrix": s.sha(b["z"].tobytes()),
        "weights": s.sha(b["w"].tobytes()),
    }
    return meta, b, held


def filename(arm, fold, seed):
    return f"{arm}-{fold}-{seed}.npz"


def pack(net, step):
    values = {
        f"{step}.{name}.{k}": v.detach().cpu().numpy().copy()
        if torch.is_tensor(v)
        else np.array(json.dumps(v, sort_keys=True, allow_nan=False))
        for name, layer in (("G", net.G), ("prior", net.prior))
        for k, v in layer.state_dict().items()
    }
    if not values or any(
        v.dtype.hasobject or (v.dtype.kind != "U" and not np.isfinite(v).all())
        for v in values.values()
    ):
        raise FloatingPointError("Bad saved state")
    return values


def unpack(net, step, payload):
    keys = set()
    for name, layer in (("G", net.G), ("prior", net.prior)):
        state = {}
        for k, initial in layer.state_dict().items():
            label = f"{step}.{name}.{k}"
            keys.add(label)
            val = payload[label]
            if torch.is_tensor(initial):
                t = torch.from_numpy(val)
                if t.dtype != initial.dtype or t.shape != initial.shape:
                    raise ValueError("Invalid shape or type")
                state[k] = t
            else:
                state[k] = json.loads(str(val))
        layer.load_state_dict(state, strict=True)
    return keys


def check_start():
    for dim in (2, 3):
        for seed in a.SEEDS:
            with torch.random.fork_rng(devices=[]):
                orig = f.model(seed, dim)
                v = new(seed, dim)
                np.testing.assert_array_equal(
                    f.sample(orig, seed, dim), f.sample(v, seed, dim)
                )
                state = pack(v, 0)
                w = new(SEEDS[0], dim)
                if unpack(w, 0, state) != set(state):
                    raise ValueError("Incomplete layers")
                np.testing.assert_array_equal(
                    f.sample(w, seed, dim), f.sample(orig, seed, dim)
                )
    print("Both dimensions reproduce both earlier initializations and restored draws")


def fit(root, x, arm, fold, seed):
    if root.resolve().is_relative_to(HERE.parents[2]):
        raise ValueError("Use a fresh external output directory")
    target = root / filename(arm, fold, seed)
    if target.exists():
        raise ValueError("Would replace saved job")
    root.mkdir(exist_ok=True, parents=True)
    meta, b, _ = proof(x, arm, fold, seed)
    rows = []
    states = {}
    gen = f.stream(b, arm, seed)
    dim = len(b["sd"])
    with torch.random.fork_rng(devices=[]):
        net = new(seed, dim)
        meta.update(status="ok", failed=None)
        for step in range(3001):
            try:
                if step:
                    net.step(next(gen))
                if step not in STEPS:
                    continue
                if net.completed_steps != step:
                    raise ValueError("Wrong number of steps")
                z = f.sample(net, seed, dim)
                item = pack(net, step)
            except (torch.linalg.LinAlgError, FloatingPointError) as exc:
                meta.update(status=type(exc).__name__, failed=step)
                break
            states.update(item)
            rows.append({"step": step, "digest": s.sha(z.tobytes())})
            print(arm, fold, seed, step, flush=True)
    meta["records"] = rows
    file = target.with_suffix(".pending")
    with file.open("xb") as out:
        np.savez_compressed(
            out,
            receipt=np.array(json.dumps(meta, allow_nan=False, sort_keys=True)),
            **states,
        )
    file.rename(target)
    print(target.name, meta["status"], flush=True)


def replay(root, x, arm, fold, seed):
    meta, b, held = proof(x, arm, fold, seed)
    draws = {}
    used = {"receipt"}
    dim = len(b["sd"])
    with (
        np.load(root / filename(arm, fold, seed), allow_pickle=False) as z,
        torch.random.fork_rng(devices=[]),
    ):
        data = json.loads(str(z["receipt"]))
        status, failed = data["status"], data["failed"]
        rows = data["records"]
        if status == "ok":
            if failed is not None:
                raise ValueError("Unexpected failure")
            expected = STEPS
        else:
            if (
                status not in ("FloatingPointError", "_LinAlgError", "LinAlgError")
                or type(failed) is not int
                or not 0 <= failed <= 3000
            ):
                raise ValueError("Unknown failure")
            expected = tuple(k for k in STEPS if k < failed)
        if meta | {"records": rows, "status": status, "failed": failed} != data or [
            v["step"] for v in rows
        ] != list(expected):
            raise ValueError("Changed input or missing checkpoint")
        model = new(seed, dim)
        for r in rows:
            step = r["step"]
            used.update(unpack(model, step, z))
            draw = f.sample(model, seed, dim)
            if r != {"step": step, "digest": s.sha(draw.tobytes())}:
                raise ValueError("Changed samples")
            draws[step] = draw
        if set(z.files) != used or len(z.files) != len(used):
            raise ValueError("Extra archive keys")
    return data, b, held, draws


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--wheel", type=Path, required=True)
    cli.add_argument("--root", type=Path)
    cli.add_argument("--fit", nargs="+", type=int)
    cli.add_argument("--replay", nargs="+", type=int)
    args = cli.parse_args()
    x = setup(args.wheel)
    check_start()
    for cmd, ids in ((fit, args.fit), (replay, args.replay)):
        if ids is None:
            continue
        if (
            not args.root
            or not set(ids) <= set(range(len(JOBS)))
            or len(ids) != len(set(ids))
        ):
            cli.error("Supply external root and unique job numbers")
        for j in ids:
            r = cmd(args.root, x, *JOBS[j])
            if r is not None:
                print(j, r[0]["status"], list(r[-1]), flush=True)
    print(len(x), "trials", len(JOBS), "fixed fits")
