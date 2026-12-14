"""Fetch the public SigCom LINCS compound signatures in a separate data directory."""

import hashlib
import time
from pathlib import Path

import h5py
import requests

URL = "https://lincs-dcic.s3.amazonaws.com/LINCS-sigs-2021/gctx/cd-coefficient/cp_coeff_mat.gctx"
SIZE = 36084518760
TAG = '"23b8c0e7d2cdafc12c0f76c38904ab9b-4302"'


def get(lo, hi, session):
    for i in range(5):
        try:
            r = session.get(
                URL,
                headers={"Range": f"bytes={lo}-{hi - 1}", "If-Match": TAG},
                timeout=(12, 40),
            )
            r.raise_for_status()
            assert (
                r.status_code == 206
                and r.headers["Content-Range"] == f"bytes {lo}-{hi - 1}/{SIZE}"
                and r.headers["ETag"] == TAG
            )
            assert len(r.content) == hi - lo
            return r.content
        except requests.RequestException:
            if i == 4:
                raise
            time.sleep(2**i)


import concurrent.futures
import os
import threading

loc = threading.local()
path = Path("cp_coeff_mat.gctx.part")
finished = path.with_suffix("")
if finished.exists():
    assert finished.stat().st_size == SIZE
    print("already present")
    raise SystemExit
status = Path("chunks")
status.mkdir(exist_ok=True)
fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o644)
os.ftruncate(fd, SIZE)
step = 8388608


def receive(i):
    lo = i * step
    hi = min(SIZE, lo + step)
    m = status / str(i)
    if (
        m.exists()
        and hashlib.md5(os.pread(fd, hi - lo, lo)).hexdigest() == m.read_text()
    ):
        return True
    if not hasattr(loc, "s"):
        loc.s = requests.Session()
    buf = get(lo, hi, loc.s)
    assert os.pwrite(fd, buf, lo) == len(buf)
    m.write_text(hashlib.md5(buf).hexdigest())
    return True


count = (SIZE + step - 1) // step
ids = list(range(count - 1, -1, -1))
start = time.monotonic()
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    for k, ok in enumerate(ex.map(receive, ids), 1):
        if k % 100 == 0 or k in [1, 5, 20, 60, count]:
            print(k, count, round(time.monotonic() - start, 1), "seconds", flush=True)
os.fsync(fd)
os.close(fd)
hashes = [bytes.fromhex((status / str(i)).read_text()) for i in range(count)]
etag = '"' + hashlib.md5(b"".join(hashes)).hexdigest() + "-" + str(count) + '"'
print(etag)
assert etag == TAG
path.rename(finished)
with h5py.File(finished, "r") as h:
    print(h["0/DATA/0/matrix"].shape)
