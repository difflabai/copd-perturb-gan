"""Diagnose a failed proposal before scoring. No change to the installed trainer."""

import argparse
import os
import traceback

import torch

from enrol import save
from preferences import folder
from propose import propose
from variation import start


def diagnose(seed, write):
    x = start("alz", seed)
    try:
        propose(x, seed, (750,))
    except torch.linalg.LinAlgError as error:
        stack = {
            frame.f_code.co_name: frame.f_locals
            for frame, _ in traceback.walk_tb(error.__traceback__)
        }
        local = stack["_whitened_burg_pullback_v17"]
        a = local["whitened"].detach().cpu()
        b = local["gram"].detach().cpu()
        if a.shape[1:] != (16, 16):
            raise ValueError("Different Jacobian")
        observed = b + 1e-3 * torch.eye(16)
        status = torch.linalg.cholesky_ex(observed).info
        idx = torch.where(status != 0)[0]
        if len(idx) == 0:
            raise ValueError("Unconfirmed failure")
        full = a.double() @ a.double().transpose(-2, -1) + 1e-3 * torch.eye(
            16, dtype=torch.float64
        )
        recovered = torch.linalg.cholesky_ex(full).info
        if not torch.isfinite(full).all():
            raise ValueError("Nonfinite input")
        diag = {
            "seed": seed,
            "examples": len(x),
            "failed_update": int(stack["propose"]["i"]),
            "MKL_CBWR": os.environ.get("MKL_CBWR", "unset"),
            "torch": str(torch.__version__),
            "failed_batch_members": idx.tolist(),
            "minor": status[idx].tolist(),
            "eigen_min_stored": torch.linalg.eigvalsh(observed[idx].double())[
                :, 0
            ].tolist(),
            "eigen_min_reformed": torch.linalg.eigvalsh(full[idx])[:, 0].tolist(),
            "eigen_max_reformed": torch.linalg.eigvalsh(full[idx])[:, -1].tolist(),
            "failed_reformed": int(torch.count_nonzero(recovered)),
        }
        print(diag)
        save(folder("alz") / f"failure-{seed}.json", diag, write)
        return
    raise ValueError("Failure did not recur under this math backend")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--seed", type=int, default=22)
    cli.add_argument("--write", action="store_true")
    a = cli.parse_args()
    diagnose(a.seed, a.write)
