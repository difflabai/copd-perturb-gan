"""Recompute the four-condition change in the observed smoke response in Figure 7."""

import argparse
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIGURE_SHA256 = "33697de83cbfecaafecaf137ca9aed3ec553adec6dc4b537fe601ecce4f608e6"


def main(figure):
    with (ROOT / "airway_coordinates.csv").open() as stream:
        panels = list(csv.DictReader(stream))
    if figure:
        from PIL import Image
        import numpy as np

        if hashlib.sha256(figure.read_bytes()).hexdigest() != FIGURE_SHA256:
            raise ValueError("image differs from the published 2100 by 1587 figure")
        pixels = np.asarray(Image.open(figure).convert("L"))

    rows = []
    groups = ["air_vehicle", "air_drug", "smoke_vehicle", "smoke_drug"]
    for p in panels:
        values = {}
        for group in groups:
            y = float(p[group + "_y"])
            if figure:
                x = int(p[group + "_x"])
                window = range(round(y) - 8, round(y) + 9)
                counts = [(pixels[i, x - 24 : x + 25] < 60).sum() for i in window]
                found = np.mean(
                    [i for i, count in zip(window, counts) if count == max(counts)]
                )
                if found != y:
                    raise ValueError(
                        f"bar coordinate differs for {group} in {p['panel']}"
                    )
            values[group] = (
                (float(p["zero_y"]) - y)
                * float(p["axis_tick"])
                / (float(p["zero_y"]) - float(p["tick_y"]))
            )
        vehicle_shift = values["smoke_vehicle"] - values["air_vehicle"]
        drug_shift = values["smoke_drug"] - values["air_drug"]
        rows.append(
            dict(
                panel=p["panel"],
                measure=p["measure"],
                donors=int(p["donors"]),
                **values,
                smoke_minus_air_vehicle=vehicle_shift,
                smoke_minus_air_drug=drug_shift,
                interaction=drug_shift - vehicle_shift,
                fraction_smoke_effect_attenuated=1 - drug_shift / vehicle_shift,
            )
        )
    with (ROOT / "airway.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: format(v, ".8g") if isinstance(v, float) else v
                    for k, v in row.items()
                }
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--figure",
        type=Path,
        help="verify extracted coordinates against the original JPEG",
    )
    main(parser.parse_args().figure)
