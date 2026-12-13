"""Compare learned neuronal representations to the same networks before training."""

import argparse
import importlib.util

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

# isort: off
from evaluate import d, locked, observed
from airway_input import HERE, save
from forecast import ASSAY, cosine, regression
from chemical import SEEDS, DRUG_SCREEN, trained
from responses import opposition
# isort: on

HARMINE = "CHEMBL269538"


def init():
    spec = importlib.util.spec_from_file_location(
        "assay_training", DRUG_SCREEN / "train.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.network


@torch.inference_mode()
def triple(fp, network):
    y = torch.as_tensor(fp, dtype=torch.float32)
    out = []
    for _ in range(3):
        net = network().cpu().eval()
        v = net[:5](y).numpy()
        if v.shape != (len(fp), 16) or np.any(v < 0):
            raise ValueError("Wrong representation")
        out.append(v)
    return out


def compare(write):
    torch.set_num_threads(1)
    network = init()
    z, _, y, axis, data = d.setup()
    train, test = np.flatnonzero(~z.test), np.flatnonzero(z.test)
    reg, labels, pred, cut = locked()
    np.testing.assert_array_equal(z.key.iloc[test].to_numpy(), labels.index)
    fp = data["fingerprint"]
    hidden, _ = trained(fp)
    np.testing.assert_allclose(hidden, data["assay"], rtol=1e-6, atol=1e-6)
    truth = observed(labels, False, False)["target"].values
    keys = labels.index.to_numpy()
    actual = opposition(truth, axis)
    row = labels.index.get_loc(HARMINE)
    hits = actual > cut
    if hits.sum() != 16 or labels.at[HARMINE, "name"] != "harmine":
        raise ValueError("Endpoint mismatch")
    results = []

    def score(method, forecast):
        q = opposition(forecast, axis)
        order = np.lexsort((keys, -q))
        take = order[:10]
        if method in pred:
            np.testing.assert_allclose(q, labels[method].values, rtol=1e-10, atol=1e-11)
            if list(keys[take]) != reg[method]:
                raise ValueError("Does not match the original list")
        results.append(
            {
                "method": method,
                "harmine_rank": int(np.flatnonzero(order == row)[0]) + 1,
                "score": q[row],
                "hits": hits[take].sum(),
                "mse": np.mean((forecast - truth) ** 2),
                "spearman": spearmanr(q, actual).statistic
                if np.ptp(q) > 1e-12
                else np.nan,
                "ten": " ".join(keys[take]),
            }
        )

    def predict(arrays):
        k = np.mean([cosine(a, train) for a in arrays], axis=0)
        return regression(k, train, test, y[train])

    # The registered arrays came from the original inference math backend.
    # Check both the fresh forward-pass error and exact stored-array prediction.
    forward_error = float(np.max(np.abs(predict(hidden) - pred[ASSAY])))
    if forward_error > 1e-6:
        raise ValueError("Different network predictions")
    print("Max fresh-forward error", forward_error)
    hidden = data["assay"]
    np.testing.assert_array_equal(predict(hidden), pred[ASSAY])
    for method in d.FULL:
        score(method, pred[method])
    for seed, a in zip(SEEDS, hidden, strict=True):
        score("assay " + str(seed), predict([a]))
    torch.manual_seed(731)
    for i in range(100):
        score(f"random {i + 1}", predict(triple(fp, network)))
        if (i + 1) % 25 == 0:
            print("completed", i + 1, flush=True)
    table = pd.DataFrame(results)
    save(HERE / "pretraining.csv", table, write)
    ref = table[table.method == ASSAY].iloc[0]
    null = table[table.method.str.startswith("random ")]
    print(table.head(15).drop(columns="ten").round(6).to_string(index=False))
    print(
        "Random at least as high",
        null.harmine_rank.le(ref.harmine_rank).sum(),
        "hit count",
        null.hits.ge(ref.hits).sum(),
        "error no worse",
        null.mse.le(ref.mse).sum(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    compare(p.parse_args().write)
