"""Verify which EMPF route runs, the real minibatches, and exact restart behavior."""

from copy import deepcopy
from itertools import islice

import numpy as np
import torch
from duration import batch_stream, fold_data
from train import create, set_condition


def equal_tree(a, b):
    if isinstance(a, torch.Tensor):
        assert torch.equal(a, b)
    elif isinstance(a, dict):
        assert a.keys() == b.keys()
        for key in a:
            equal_tree(a[key], b[key])
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b)
        for left, right in zip(a, b, strict=True):
            equal_tree(left, right)
    else:
        assert a == b


def main():
    torch.set_num_threads(1)
    data = fold_data(0, "inner")
    seed = 11
    old, old_nets = create(seed, 20000, native_condition=False)
    native, nets = create(seed, 20000, native_condition=True)
    for name in ("models", "initial_lrs", "streams"):
        equal_tree(old.state_dict()[name], native.state_dict()[name])

    # Reconstruct the legacy minibatches independently of the new sampler.
    r = np.random.default_rng(seed)
    order = [0, 1]
    fixed = batch_stream(data, seed, "native_fixed")
    fresh = batch_stream(data, seed, "native_all")
    for step in range(100):
        if step % 2 == 0:
            r.shuffle(order)
        k = order[step % 2]
        ix = r.choice(len(data["pool"][k]), 64, replace=False)
        k_fixed, x_fixed = next(fixed)
        k_fresh, _ = next(fresh)
        assert k == k_fixed == k_fresh
        np.testing.assert_array_equal(x_fixed, data["pool"][k][ix])

    x = torch.from_numpy(data["pool"][0][:64])
    for k in (0, 1):
        set_condition(nets, k)
        set_condition(old_nets, k)
        before, after = old_nets[1](x), nets[1](x)
        assert torch.equal(before, after)
        assert not before._empf_conditioned and after._empf_conditioned
        (labels,) = after._empf_cond_tensors
        assert labels.dtype == torch.long and labels.eq(k).all()
    old.step(x)
    assert (
        old.opt_d.record.proto_initialized and old.opt_d.record.ema_cond_energy == 0.5
    )

    for arm in ("native_fixed", "native_all"):
        batches = list(islice(batch_stream(data, seed, arm), 16))

        def advance(trainer, networks, segment):
            for label, rows in segment:
                set_condition(networks, label)
                trainer.step(torch.from_numpy(rows))

        uninterrupted, nets = create(seed, 20000, native_condition=True)
        advance(uninterrupted, nets, batches[:6])
        saved = deepcopy(uninterrupted.state_dict())
        advance(uninterrupted, nets, batches[6:])
        resumed, nets = create(seed, 20000, native_condition=True)
        resumed.load_state_dict(saved)
        advance(resumed, nets, batches[6:])
        equal_tree(uninterrupted.state_dict(), resumed.state_dict())
        record = resumed.opt_d.record
        assert resumed.completed_steps == record.observed_steps == 16
        assert record.ema_cond_energy != 0.5 and not record.proto_initialized
        print(
            f"{arm}: exact restart, conditional diagnosis observed, no pooled prototypes"
        )
    print(
        "Initial parameters, critic values and 100 fixed-pool real batches matched the original."
    )


if __name__ == "__main__":
    main()
