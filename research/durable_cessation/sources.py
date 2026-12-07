"""Read the source figure at its native resolution and verify Ellerbeck Table 2."""

import hashlib
import io
import json
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
FIGURE_PDF = (
    "https://allwales.icst.org.uk/wp-content/uploads/2020/07/The-Lung-Health-Study.pdf"
)
ELLERBECK = "https://pmc-oa-opendata.s3.amazonaws.com/PMC6324503.1/PMC6324503.1.xml"

# Figure 1 is a 1035 x 626 monochrome stencil. Rows follow the respective
# branches from left to right. Keep plotted numbers in the original units.
STAY_QUIT = [
    (272, 61, 320, 89),
    (433, 59, 484, 88),
    (597, 78, 642, 109),
    (761, 88, 804, 114),
    (923, 122, 970, 151),
]
STAY_SMOKING = [
    (260, 242, 333, 273),
    (419, 285, 490, 315),
    (581, 342, 655, 367),
    (746, 406, 815, 436),
    (909, 459, 978, 487),
]
RESUME = [
    (478, 100, 527, 127),
    (651, 109, 687, 131),
    (797, 241, 831, 270),
    (956, 197, 986, 222),
]
STOP = [
    (480, 145, 529, 170),
    (644, 189, 686, 215),
    (806, 280, 846, 307),
    (921, 389, 967, 416),
]


def fetch(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.content


def read_labels(image, boxes, invert):
    numbers = []
    for box in boxes:
        crop = image.crop(box)
        if invert:
            crop = ImageOps.invert(crop)
        crop = ImageOps.expand(crop, border=6, fill=255)
        crop = crop.resize((crop.width * 3, crop.height * 3))
        encoded = io.BytesIO()
        crop.save(encoded, format="PNG")
        result = subprocess.run(
            [
                "tesseract",
                "stdin",
                "stdout",
                "--psm",
                "7",
                "-c",
                "tessedit_char_whitelist=0123456789",
            ],
            input=encoded.getvalue(),
            capture_output=True,
            check=True,
        )
        numbers.append(int(result.stdout.strip()))
    return numbers


def figure_paths():
    pdf = fetch(FIGURE_PDF)
    if (
        hashlib.sha256(pdf).hexdigest()
        != "193d8b1a4febf9d14cfe77a160706896de58e3be0d60a51e2015f13464f44b7e"
    ):
        raise ValueError("Source PDF differs from the reviewed Scanlon paper")
    with tempfile.TemporaryDirectory() as temp:
        stem = Path(temp) / "figure"
        subprocess.run(
            ["pdfimages", "-f", "4", "-l", "4", "-png", "-", str(stem)],
            input=pdf,
            check=True,
        )
        with Image.open(stem.with_name("figure-000.png")) as source:
            image = source.convert("L")
        assert image.size == (1035, 626)
    quit = read_labels(image, STAY_QUIT, True)
    smoking = read_labels(image, STAY_SMOKING, False)
    resume, stop = read_labels(image, RESUME, True), read_labels(image, STOP, True)
    return [
        {
            "from_year": i + 1,
            "early_abstinent": [quit[i], quit[i + 1], resume[i]],
            "early_smoking": [smoking[i], stop[i], smoking[i + 1]],
        }
        for i in range(4)
    ]


def external_counts():
    article = ET.fromstring(fetch(ELLERBECK))
    table = article.find(".//table-wrap[@id='zoi180108t2']/table")
    output = {"standard": {}, "extended": {}}
    labels = {
        "Biochemically verified 7-d abstinence": "month12",
        "Sustained abstinence at 6 mo": "both",
        "Biochemically verified abstinence at mo 6": "month6",
    }
    header = " ".join(table.find("thead").itertext()).replace("\u2009", " ")
    for name, prefix in [("standard", "SSC"), ("extended", "LT-NRT")]:
        if f"{prefix} (n = 197)" not in header:
            raise ValueError("Unexpected arm header")
        output[name]["participants"] = 197
    for row in table.findall(".//tbody/tr"):
        cells = ["".join(c.itertext()).strip() for c in row.findall("td")]
        for label, key in labels.items():
            if cells[0].startswith(label):
                output["standard"][key] = int(cells[2].split()[0])
                output["extended"][key] = int(cells[3].split()[0])
    return output


if __name__ == "__main__":
    source = json.loads((ROOT / "development.json").read_text())["groups"]
    reference = json.loads((ROOT / "observations.json").read_text())
    paths = figure_paths()
    for key, row in zip(["early_abstinent", "early_smoking"], source, strict=True):
        assert paths[0][key] == [
            row["total"],
            row["documented_quit"],
            row["documented_smoking"],
        ]
    assert paths[1:] == reference["later_scanlon_paths"]
    assert external_counts() == reference["ellerbeck"]
    print(
        "Verified 18 figure labels and the independent trial's two visit margins and joint counts"
    )
