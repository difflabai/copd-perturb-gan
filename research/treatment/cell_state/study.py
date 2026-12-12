"""One prompt per registered parent, level and aggregate cell state."""

import argparse
import hashlib
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

HOME = Path(__file__).resolve().parent
sys.path[:0] = [str(HOME.parent / "lincs"), str(HOME.parent)]
from catalogue import paths, registry
from generate import REVISION, batches, snapshot

ANCHORS = {"copd": [0.5, 5.0], "alz": [1.0], "osteo": [3.0]}


def write_or_check(path, frame, write):
    val = frame.to_csv(index=False, float_format="%.12g")
    if write:
        path.write_text(val)
    else:
        assert path.read_text() == val, path


PROFILES = ("reference", "direct", "conditional", "separate")


def treatments():
    return {d: f.parent / "cell_state" for d, f in paths().items()}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def design(d, root):
    original = registry(root)
    b = original.drop_duplicates("key").sort_values("key").reset_index(drop=True)
    b = b[["key", "number", "name", "parent", "series"]]
    b["display"] = b.name.str.strip()
    rows = []
    for r in b.itertuples():
        for level in ANCHORS[d]:
            rows.append(
                {
                    "name": r.display,
                    "smiles": r.parent,
                    "um": f"{level:g}",
                    "key": r.key,
                }
            )
    t = pd.DataFrame(rows)
    assert t.name.ne("").all() and t.smiles.ne("").all()
    assert not t.duplicated(["name", "um"]).any()
    return t


@lru_cache(maxsize=1)
def encoder():
    return AutoTokenizer.from_pretrained(snapshot(), padding_side="left")


def tokenize(text):
    return np.asarray(encoder().encode(text, add_special_tokens=False), dtype=np.int64)


def all_prompts(d, root, write=False):
    sd = snapshot()
    t = design(d, root)
    write_or_check(root / "drugs.csv", t, write)
    idx = t.set_index(t.name + "@" + t.um)
    prompts = {}
    rows = []
    diff = []
    for _, cfg, strings, basis in batches(
        root, sd, panel=t.to_dict("records"), seeds=(61,)
    ):
        state = cfg["profile"]
        assert cfg["revision"] == REVISION
        part = dict(zip(cfg["keys"], strings, strict=True))
        assert part.pop("blank2") == part["blank1"]
        first = part["blank1"]
        source = (
            first.split("\nSource: ")[1]
            .split("\n\nMean Global prediction: ")[0]
            .split()
        )
        avg = (
            first.split("\n\nMean Global prediction: ")[1].split("\nTarget:")[0].split()
        )
        assert len(source) == len(avg) == len(set(source)) == len(set(avg)) == 1000
        if state == "reference":
            s0 = source
            a0 = avg
        diff.append(
            {
                "state": state,
                "vocabulary": len(basis),
                "new_source": len(set(source) - set(s0)),
                "changed_positions": sum(a != b for a, b in zip(s0, source)),
                "new_mean": len(set(avg) - set(a0)),
                "changed_mean_positions": sum(a != b for a, b in zip(a0, avg)),
                "source_sha": digest(" ".join(source)),
                "mean_sha": digest(" ".join(avg)),
            }
        )
        # Determine the pre-source vector from an exact common prefix of input tokens.
        for code in ["blank1", *idx.index]:
            text = part[code]
            label = digest(text)
            prefix = text.split("\n\nSource: ")[0] + "\n\n"
            if code == "blank1":
                key = "blank"
                name = "none"
                dose = "0"
            else:
                item = idx.loc[code]
                key = item["key"]
                name = item["name"]
                dose = item.um
            prompts.setdefault(label, text)
            rows.append(
                {
                    "state": state,
                    "key": key,
                    "name": name,
                    "um": dose,
                    "prefix_hash": digest(prefix),
                    "prompt_hash": label,
                }
            )
    table = pd.DataFrame(rows)
    assert tuple(table.state.unique()) == PROFILES
    assert not table.duplicated(["state", "key", "um"]).any()
    assert table.groupby(["key", "um"]).prefix_hash.nunique().eq(1).all()
    assert table.groupby(["key", "um"]).size().eq(len(PROFILES)).all()
    write_or_check(root / "states.csv", pd.DataFrame(diff), write)
    write_or_check(root / "prompts.csv", table, write)
    return table, prompts


def encoded(prompts):
    # Avoid batch padding. This is important when comparing very small differences.
    ids = encoder()(list(prompts.values()), add_special_tokens=False)["input_ids"]
    out = {}
    for (label, text), t in zip(prompts.items(), ids, strict=True):
        prefix = text.split("\n\nSource: ")[0] + "\n\n"
        token_prefix = tokenize(prefix)
        assert t[0] == encoder().bos_token_id and len(t) < 12000
        assert np.array_equal(t[: len(token_prefix)], token_prefix)
        out[label] = (np.asarray(t, dtype=np.int64), len(token_prefix) - 1)
    return out


def run(write):
    for d, r in treatments().items():
        table, prompts = all_prompts(d, r, write)
        data = encoded(prompts)
        checks = [
            (h, len(t), i, hashlib.sha256(t.astype("<i8").tobytes()).hexdigest())
            for h, (t, i) in data.items()
        ]
        rec = pd.DataFrame(
            checks, columns=["prompt_hash", "tokens", "pre_source_index", "token_sha"]
        )
        write_or_check(r / "tokenization.csv", rec, write)
        print(
            d,
            len(table),
            len(data),
            rec.tokens.min(),
            rec.tokens.max(),
            rec.tokens.sum(),
            flush=True,
        )
        print(
            pd.read_csv(r / "states.csv").iloc[:, :6].to_string(index=False), flush=True
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    run(ap.parse_args().write)
