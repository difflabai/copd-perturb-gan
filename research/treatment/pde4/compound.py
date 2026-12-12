"""Transfer the A549 response model to tanimilast. Never read COPD trial RNA."""

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from rdkit import Chem

from visits import HERE, save

CORE = HERE.parent / "mechanisms"
BIOPSY = Path(os.environ["BONE"]) / "research/treatment/biopsy"
sys.path[:0] = [str(CORE), str(BIOPSY)]
from enrol import component_labels, loaded, place
from estradiol import fitmeans
from forecast import FULL, SIZES, chemical, curve, language, predict
from represent import (
    STATES,
    entries,
    environment,
    features,
    load_model,
    pack,
    tensor_digest,
    unpack,
    vectors,
)
from responses import average, raw

KEY = "PUBCHEM70662473"
EXACT = "VCFBPAOSTLMYIV-SANMLTNESA-N"
URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/tanimilast/property/SMILES,InChIKey,MolecularWeight/JSON"


def input_row(data):
    p = data / "pdeair/tanimilast.json"
    if p.exists():
        blob = p.read_bytes()
    else:
        with urlopen(URL, timeout=45) as stream:
            blob = stream.read()
    (r,) = json.loads(blob)["PropertyTable"]["Properties"]
    if (
        r["InChIKey"] != EXACT
        or r["CID"] != 70662473
        or Chem.MolToInchiKey(Chem.MolFromSmiles(r["SMILES"])) != EXACT
    ):
        raise ValueError("Incorrect active parent")
    if not p.exists():
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(blob)
    single = pd.DataFrame(
        [
            {
                "key": KEY,
                "name": "tanimilast",
                "smiles": r["SMILES"],
                "inchikey": EXACT,
                "um": "10",
            }
        ]
    )
    z, checks = features(single)
    if (
        checks.at[0, "unknown"]
        or Chem.MolToInchiKey(Chem.MolFromSmiles(checks.at[0, "tau_parent"])) != EXACT
    ):
        raise ValueError("Tokenization or parent")
    single["parent"] = checks.tau_parent
    single["prior_tau"] = checks.tau_train
    return single, z, checks


def families(single):
    roots = pd.read_csv(CORE / "linkage.csv", keep_default_na=False)
    if (
        len(roots) != 2575
        or not roots.key.is_unique
        or roots.inchikey.str[:14].eq(EXACT[:14]).any()
    ):
        raise ValueError("Catalogue has changed")
    roots = roots[roots.parent.ne("")].reset_index(drop=True)
    joint = pd.concat(
        [roots[["key", "parent"]], single[["key", "parent"]]], ignore_index=True
    )
    labels = component_labels(joint.parent)
    excluded = set(roots.loc[labels[:-1] == labels[-1], "family"])
    families = roots.set_index("key").family
    if set(roots.loc[roots.family.isin(excluded), "key"]) != set(
        joint.key.iloc[:-1][labels[:-1] == labels[-1]]
    ):
        raise ValueError("Partial family")
    t = loaded("copd")
    assert t.family.tolist() == families.loc[t.key].tolist()
    t.loc[t.family.isin(excluded), "test"] = True
    query = single.assign(test=True, family=KEY)
    combined = pd.concat([t, query], ignore_index=True)
    if (
        not combined.key.is_monotonic_increasing
        or not combined.key.is_unique
        or not combined.test.iloc[-1]
    ):
        raise ValueError("Duplicate compound")
    return combined, excluded


def prompts(single, device, write, mode):
    rec = list(entries("copd", single))
    meta = pd.DataFrame([q for q, v in rec])
    p = place("copd")
    known = pd.read_csv(p / "prompts.csv", keep_default_na=False)
    pd.testing.assert_frame_equal(
        meta[meta.key == "blank"].reset_index(drop=True),
        known[known.key == "blank"].reset_index(drop=True),
    )
    assert len(rec) == 4 and set(meta.state) == set(STATES)
    save("context.csv", meta, write and mode == "prepare")
    if mode == "prepare":
        return {}
    dest = HERE / "tanimilast_states.npz"
    if mode == "forward":
        model = load_model(device)
        save("environment.csv", pd.DataFrame([environment(model, device)]), write)
        bits = np.stack([s for _, s in vectors(rec, model, device, "tanimilast")])
        pack(dest, {"bits": bits, "hashes": meta["hash"].to_numpy(dtype=str)}, write)
    with np.load(dest, allow_pickle=False) as z:
        np.testing.assert_array_equal(z["hashes"], meta["hash"].to_numpy())
        bits = z["bits"]
    x = unpack(bits).astype(float)
    if x.shape != (4, 2, 2560) or not np.isfinite(x).all():
        raise ValueError("Invalid state")
    if mode == "forward":
        return {}
    out = {}
    with np.load(p / "states.npz", allow_pickle=False) as v:
        assert v["keys"][0] == "blank"
        for k in STATES:
            i, j = meta.index[meta.state.eq(k)]
            assert meta.at[i, "key"] == "blank" and meta.at[j, "key"] == KEY
            np.testing.assert_array_equal(bits[i, 1], v[k][0])
            out[k] = x[[j], 1] - x[[i], 1]
            if k == "separate":
                np.testing.assert_array_equal(bits[i, 0], v["prefix"][0])
                out["prefix"] = x[[j], 0] - x[[i], 0]
    return out


def join(train, special, n):
    if set(train) != set(special):
        raise ValueError("Mismatched inputs")
    outputs = {}
    for key, z in train.items():
        axis = 1 if key == "assay" else 0
        if z.shape[axis] != n or special[key].shape[axis] != 1:
            raise ValueError("Shape mismatch")
        outputs[key] = np.concatenate([z, special[key]], axis=axis)
    return outputs


def main(a):
    mode = "prepare" if a.prepare else "forward" if a.forward else "replay"
    single, extra, checks = input_row(a.data)
    save("structure.csv", single, a.prepare and a.write)
    save("chemistry.csv", checks, a.prepare and a.write)
    extra.update(prompts(single, a.device, a.write, mode))
    if mode == "forward":
        return
    t, fam = families(single)
    training = loaded("copd")
    data = chemical("copd", training)
    if not a.prepare:
        data.update(language("copd", training))
    data = join(data, extra, len(training))
    inputs, values = raw(False)
    rows = []
    planned = []
    phase = inputs["copd"]
    if phase.test.any() or set(phase.use) != {"target"}:
        raise ValueError("Reserved labels")
    obs = average(values, phase, t.key, "target")
    predictions = {"gene": values.columns.to_numpy()}
    query = np.array([len(training)])
    if not np.isnan(obs[t.test]).all():
        # Other members of newly excluded families are never used in a fit.
        known = t.test.copy()
        known.iloc[:-1] = training.test.to_numpy()
        if not np.isnan(obs[known]).all():
            raise ValueError("Out of partition")
    for ratio in SIZES:
        idx = curve(t, ratio)
        if t.iloc[idx].test.any() or set(t.iloc[idx].family) & fam:
            raise ValueError("Family overlap")
        y = obs[idx]
        pred = predict(data, t, idx, query, y)
        planned.append(
            {
                "size": ratio,
                "training": len(idx),
                "families": t.iloc[idx].family.nunique(),
                "additional_exclusions": int(
                    (~training.test & training.family.isin(fam)).sum()
                ),
                "excluded_families": " ".join(sorted(fam)),
                "training_key_hash": tensor_digest(t.key.iloc[idx].to_numpy(dtype=str)),
                "training_rna_hash": tensor_digest(y),
            }
        )
        print(ratio, len(idx), len(fam), len(pred), flush=True)
        if a.prepare:
            continue
        means = fitmeans(data, t, idx, y)
        if set(pred) != set(FULL) or set(means) != set(FULL):
            raise ValueError("Missing method")
        for k, v in pred.items():
            tag = f"{k}|{ratio:g}"
            predictions[tag + "|full"] = v[0]
            predictions[tag + "|centered"] = v[0] - means[k]
            rows.append(
                {
                    "method": k,
                    "size": ratio,
                    "hash": tensor_digest(v[0]),
                    "center_hash": tensor_digest(means[k]),
                }
            )
    save("training.csv", pd.DataFrame(planned), a.prepare and a.write)
    if not a.prepare:
        save("forecasts.csv.gz", pd.DataFrame(predictions), a.write)
        save("prediction_hashes.csv", pd.DataFrame(rows), a.write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--device", default="cuda:1")
    p.add_argument("--write", action="store_true")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--forward", action="store_true")
    main(p.parse_args())
