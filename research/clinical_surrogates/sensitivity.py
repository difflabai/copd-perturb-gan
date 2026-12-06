"""Post hoc check of trial-reported adjusted pairwise contrasts in GLOW1 and SHINE."""

import argparse
import shutil

import pandas as pd
from score import score
from study import FORMULATION, ROOT, fit, freeze, prepare

DIRECT = ROOT / "reported_contrasts"


def prepare_sensitivity():
    DIRECT.mkdir(exist_ok=True)
    train = prepare().set_index("study")
    direct = pd.read_csv(ROOT / "direct_contrasts.csv").set_index("study")
    if direct.index.duplicated().any() or not direct.index.isin(train.index).all():
        raise ValueError("Direct comparisons must map to distinct source studies")
    train.loc[direct.index, "proxy"] = direct.trough_fev1_advantage_ml
    train.loc[direct.index, "target"] = direct.sgrq_advantage
    train = train.reset_index()
    train.to_csv(DIRECT / "development.csv", index=False)
    shutil.copyfile(ROOT / "reserved_inputs.csv", DIRECT / "reserved_inputs.csv")
    return train


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "fit", "replay"])
    parser.add_argument("variant", nargs="?", choices=FORMULATION["variants"])
    parser.add_argument("seed", nargs="?", type=int, choices=FORMULATION["seeds"])
    args = parser.parse_args()
    if args.action == "fit":
        if args.variant is None or args.seed is None:
            parser.error("fit requires a variant and seed")
        fit(args.variant, args.seed, False, study_dir=DIRECT)
    else:
        train = prepare_sensitivity()
        if args.action == "replay":
            freeze(train, study_dir=DIRECT)
            score(study_dir=DIRECT)


if __name__ == "__main__":
    main()
