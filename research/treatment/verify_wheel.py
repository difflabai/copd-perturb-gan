"""Check the running implementation against the actual published ParticleGAN wheel."""

import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import particlegan

RELEASE = "0.18.0"
WHEEL_SHA256 = "78d6c4ae71745f9da769792e64e91bab45648ea361ac895608db2e5fe930d9b8"


def published(data):
    latest = data["info"]["version"]
    if latest != RELEASE:
        raise ValueError(
            f"PyPI now lists ParticleGAN {latest}. Recheck the formulation and rerun on the new release."
        )
    wheels = [
        row
        for row in data["urls"]
        if row["packagetype"] == "bdist_wheel" and not row["yanked"]
    ]
    if len(wheels) != 1 or wheels[0]["digests"]["sha256"] != WHEEL_SHA256:
        raise ValueError("Published wheel digest or availability changed")
    return latest


def current():
    with urlopen("https://pypi.org/pypi/particlegan/json", timeout=25) as response:
        data = json.load(response)
    print("Latest release on PyPI", published(data))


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
    ap.add_argument(
        "--latest",
        action="store_true",
        help="Also check the current release against PyPI",
    )
    opts = ap.parse_args()
    if opts.latest:
        current()
    audit(opts.wheel)
