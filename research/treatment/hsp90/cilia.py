"""Read the human CBF comparator in Figure 6B. Pixel bounds, not participant uncertainty."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from rdkit import Chem
from rdkit.Chem import Descriptors

from airway_input import CORE, HERE, save

PDF = "27f7402b50ad5f7083d0b9e82501a1124e28513f49316fadd8a8612915781de2"


def locate(image, x, y, radius, min_count, threshold):
    # ±3 rows around the visually identified bar top excludes its lower error cap.
    region = image[y - 3 : y + 4, x - radius : x + radius + 1]
    hits = np.flatnonzero((region < threshold).sum(1) >= min_count)
    if len(hits) < 1 or len(hits) > 5 or np.any(np.diff(hits) != 1):
        raise ValueError("Ambiguous mark")
    return hits.mean() + y - 3


def extract(image, threshold):
    ticks = np.array([locate(image, 537, y, 4, 5, threshold) for y in [294, 214, 135]])
    zero = ticks[0]
    scale = (ticks[0] - ticks[2]) / 0.2
    if abs(ticks[1] - (zero - 0.1 * scale)) > 1 or not 780 < scale < 810:
        raise ValueError("CBF axis calibration")
    highs = []
    for name, x, y in [
        ("apigenin", 565, 168),
        ("apigenin + receptor antagonist", 600, 273),
        ("apigenin + geldanamycin", 636, 244),
        ("apigenin + BIIB021", 671, 246),
        ("apigenin + VER 155008", 706, 176),
    ]:
        top = locate(image, x, y, 11, 15, threshold)
        if not 130 < top < zero:
            raise ValueError("Bar outside graph")
        highs.append(
            {
                "threshold": threshold,
                "condition": name,
                "x": x,
                "y": top,
                "baseline": zero,
                "pixels_per_unit": scale,
                "normalized": 1 + (zero - top) / scale,
                "low": 1 + (zero - top - 4) / (scale + 20),
                "high": 1 + (zero - top + 4) / (scale - 20),
            }
        )
    return pd.DataFrame(highs)


def clinical():
    # Harmine + placebo row, Table 1, doi:10.1093/ijnp/pyaf001.
    peak = 33.5
    panel = pd.read_csv(CORE / "panel.csv")
    (smiles,) = panel.loc[panel.name == "harmine", "smiles"]
    mol = Chem.MolFromSmiles(smiles)
    if Chem.MolToInchiKey(mol) != "BXNJHAXVSOCGBA-UHFFFAOYSA-N":
        raise ValueError("Parent structure")
    mw = Descriptors.MolWt(mol)
    levels = np.asarray([0.37037, 1.11111, 3.33333, 10])
    return pd.DataFrame(
        {
            "measured_ng_ml": peak,
            "mass_g_mol": mw,
            "total_peak_um": peak / mw,
            "nominal_um": levels,
            "ratio_to_total_peak": levels * mw / peak,
        }
    )


def main(root, write):
    path = root / "cilia-paper.pdf"
    if hashlib.sha256(path.read_bytes()).hexdigest() != PDF:
        raise ValueError("Use PMC9101439.1 article PDF")
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "panel"
        subprocess.run(
            ["pdfimages", "-f", "14", "-l", "14", "-png", str(path), str(prefix)],
            check=True,
        )
        im = np.asarray(Image.open(str(prefix) + "-000.png").convert("L"))
        if im.shape != (509, 1586):
            raise ValueError("Different image")
    t = pd.concat([extract(im, k) for k in [90, 72, 117]], ignore_index=True)
    save(HERE / "cilia.csv", t, write)
    print(t.iloc[:5].round(4).to_string(index=False))
    q = clinical()
    save(HERE / "harmine_exposure.csv", q, write)
    print(q.round(3).to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    main(args.root, args.write)
