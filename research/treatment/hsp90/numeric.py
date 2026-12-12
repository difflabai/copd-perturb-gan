"""Record a failed Cholesky operation. Only the unmodified trainer can supply draws."""

import json
import os
import subprocess
import sys
import tempfile
import traceback

import numpy as np
import torch

# isort: off
from airway_input import HERE
from propose import propose
from represent import tensor_digest
# isort: on

RUN = """
import os,sys,numpy as np
from airway_input import HERE
from propose import propose,build
from variation import alternate
if 'MKL_CBWR' in os.environ:raise ValueError('Backend not reset')
x=np.load(sys.argv[1],allow_pickle=False)
try:
 out=propose(x,int(sys.argv[3]),(1200,),alternate if sys.argv[4]=='alternate' else build)[1200]
except Exception as err:
 import torch
 if not isinstance(err,torch.linalg.LinAlgError):raise
 print(str(err),file=sys.stderr)
 sys.exit(73)
np.save(sys.argv[2],out,allow_pickle=False)
"""


def capture(error):
    stack = {
        frame.f_code.co_name: frame.f_locals
        for frame, _ in traceback.walk_tb(error.__traceback__)
    }
    local = stack["_whitened_burg_pullback_v17"]
    a = local["whitened"].detach().cpu()
    b = local["gram"].detach().cpu()
    eye = torch.eye(b.shape[-1])
    redo = a.double() @ a.double().mT + 1e-3 * eye.double()
    orig = b + 1e-3 * eye
    status = torch.linalg.cholesky_ex(orig).info
    j = torch.where(status != 0)[0]
    if not len(j) or not torch.isfinite(redo).all():
        raise ValueError("Unconfirmed issue")
    return {
        "update": int(stack["propose"]["i"]),
        "failed_batch": j.tolist(),
        "minor": status[j].tolist(),
        "eigen_min_stored": torch.linalg.eigvalsh(orig[j].double())[:, 0].tolist(),
        "eigen_min_reformed": torch.linalg.eigvalsh(redo[j])[:, 0].tolist(),
        "reformed_failures": int(
            torch.count_nonzero(torch.linalg.cholesky_ex(redo).info)
        ),
        "message": str(error),
    }


def path(method, seed):
    return HERE / f"failure-{method.lower().replace(' ', '-')}-{seed}.json"


def run(method, x, seed, builder, write):
    try:
        return propose(x, seed, (1200,), builder)[1200]
    except torch.linalg.LinAlgError as err:
        diag = capture(err)
    print("Failure", method, seed, diag)
    clean = os.environ.copy()
    first = clean.pop("MKL_CBWR")
    target = path(method, seed)
    with tempfile.TemporaryDirectory() as tmp:
        a = tmp + "/in.npy"
        b = tmp + "/out.npy"
        np.save(a, x, allow_pickle=False)
        result = subprocess.run(
            [sys.executable, "-B", "-u", "-c", RUN, a, b, str(seed), builder.__name__],
            check=False,
            env=clean,
            cwd=HERE,
            text=True,
            stderr=subprocess.PIPE,
        )
        if result.returncode not in (0, 73):
            raise ValueError(result.stderr)
        val = None if result.returncode else np.load(b, allow_pickle=False)
    details = dict(
        method=method,
        seed=seed,
        examples=tensor_digest(x),
        backend=first,
        torch=str(torch.__version__),
        **diag,
        retry="default",
        completed=val is not None,
        retry_error=result.stderr.splitlines()[-1] if val is None else None,
    )
    content = json.dumps(details, indent=2, allow_nan=False) + "\n"
    if write:
        target.write_text(content)
    if json.loads(target.read_text()) != details:
        raise ValueError("Failure did not replay")
    return val


def omitted(method, seed):
    item = path(method, seed)
    return item.is_file() and not json.loads(item.read_text())["completed"]
