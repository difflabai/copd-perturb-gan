"""Reproduce an optimizer failure with 20 bounded vectors. No biomedical data needed for replay."""

import argparse
import hashlib
import json
import os
import sys
import traceback
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mechanisms"))
from propose import propose
from v17 import SEEDS, VERSION


def inspect_failure(exc):
    f = {
        frame.f_code.co_name: frame.f_locals
        for frame, _ in traceback.walk_tb(exc.__traceback__)
    }
    local = f["_whitened_burg_pullback_v17"]
    w = local["whitened"].detach().cpu()
    g = local["gram"].detach().cpu()
    if (
        not torch.isfinite(w).all()
        or w.shape[1:] != (16, 16)
        or w.dtype != torch.float32
    ):
        raise ValueError("Different failure")
    identity = torch.eye(16)
    x = g + 1e-3 * identity
    double = w.double() @ w.double().mT + 1e-3 * identity.double()
    original = torch.linalg.cholesky_ex(x).info
    ix = torch.where(original != 0)[0]
    if not len(ix):
        raise ValueError("Failure did not reproduce")

    def summary(v):
        errors = torch.linalg.cholesky_ex(v).info
        return {
            "failed": int((errors != 0).sum()),
            "min_eigenvalue": torch.linalg.eigvalsh(v[ix].double())[:, 0].tolist(),
            "max_eigenvalue": torch.linalg.eigvalsh(v[ix].double())[:, -1].tolist(),
        }

    return {
        "message": str(exc),
        "update": int(f["propose"]["i"]),
        "batch": ix.tolist(),
        "minor": original[ix].tolist(),
        "fp32": summary(x),
        "stored_cast_fp64": summary(x.double()),
        "rebuilt_fp64": summary(double),
        "max_abs_difference_by_failed_matrix": (x[ix].double() - double[ix])
        .abs()
        .amax((1, 2))
        .tolist(),
    }


def bind(path, data, write):
    value = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        path.write_text(value)
    if path.read_text() != value:
        raise ValueError("Changed artifact " + str(path))


def run(extract, write):
    if os.environ.get("MKL_CBWR") != "COMPATIBLE":
        raise ValueError("Run with MKL_CBWR=COMPATIBLE")
    path = HERE / "examples.json"
    if extract:
        from feedback_train import archive
        from fitness import initial, sources

        src = sources("osteo", "full")["initial"]
        rows = {}
        for seed in SEEDS:
            start, ix, *_ = initial(src, seed)
            if archive("osteo", "full", seed, start[ix]) is not None:
                raise ValueError("Expected missing primary")
            rows[str(seed)] = start[ix].tolist()
        bind(path, rows, write)
    table = json.loads(path.read_text())
    failures = []
    for seed in SEEDS:
        x = np.asarray(table[str(seed)], dtype="<f8")
        try:
            propose(x, seed, (1200,))
        except torch.linalg.LinAlgError as exc:
            evidence = inspect_failure(exc)
            print(
                seed,
                evidence["update"],
                [
                    evidence[k]["failed"]
                    for k in ("fp32", "stored_cast_fp64", "rebuilt_fp64")
                ],
                flush=True,
            )
            failures.append(
                dict(
                    seed=seed,
                    sha256=hashlib.sha256(x.tobytes()).hexdigest(),
                    **evidence,
                )
            )
        else:
            raise ValueError("No failure on this system")
    bind(
        HERE / "diagnostic.json",
        {
            "torch": torch.__version__,
            "particlegan": VERSION,
            "backend": "COMPATIBLE",
            "results": failures,
        },
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--extract", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.extract, a.write)
