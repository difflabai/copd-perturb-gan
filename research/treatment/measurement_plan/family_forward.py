"""Use the exact frozen CellGemma model on the previously unused concentrations."""

import argparse
from unittest.mock import patch

import gemma_forward
from common import PINS
from family_inputs import OUT, prompts, roster

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    with patch.multiple(gemma_forward, OUT=OUT, prompts=prompts, roster=roster):
        gemma_forward.run(args.disease, args.device, args.write)
