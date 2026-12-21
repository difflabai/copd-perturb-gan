"""Check the running implementation against the actual published ParticleGAN wheel."""

import argparse
from pathlib import Path

from current_v17.active_release import RELEASE, WHEEL_SHA256, audit, current, published

__all__ = ["RELEASE", "WHEEL_SHA256", "audit", "current", "published"]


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
