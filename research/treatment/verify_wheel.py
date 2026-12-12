"""Check the running implementation against the actual published ParticleGAN wheel."""

import argparse
import hashlib
import importlib.metadata as md
from pathlib import Path
from zipfile import ZipFile

import particlegan

RELEASE = "0.18.0"
WHEEL_SHA256 = "78d6c4ae71745f9da769792e64e91bab45648ea361ac895608db2e5fe930d9b8"


def audit(wheel):
    if hashlib.sha256(wheel.read_bytes()).hexdigest() != WHEEL_SHA256:
        raise ValueError("Wheel hash mismatch")
    dist = md.distribution("particlegan")
    package = Path(particlegan.__file__).resolve().parent
    if (
        dist.version != RELEASE
        or Path(dist.locate_file("particlegan")).resolve() != package
    ):
        raise ValueError("ParticleGAN version or import path mismatch")
    with ZipFile(wheel) as z:
        parts = [
            x for x in z.namelist() if x.endswith(".py") and ".dist-info/" not in x
        ]
        installed = {
            p.relative_to(package.parent).as_posix()
            for top in {x.split("/")[0] for x in parts}
            for p in (package.parent / top).rglob("*.py")
        }
        if set(parts) != installed or len(parts) != 269:
            raise ValueError("Wrong set of ParticleGAN files")
        for name in parts:
            if z.read(name) != (package.parent / name).read_bytes():
                raise ValueError("Changed ParticleGAN module " + name)
    print("ParticleGAN", RELEASE, len(parts), "Python files match the published wheel")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("wheel", type=Path)
    audit(ap.parse_args().wheel)
