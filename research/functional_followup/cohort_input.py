"""Walking distance from the blinded-assessor randomized trial of added ACBT."""

import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
import pandas as pd

SOURCE = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0349597.s001"
SHA256 = "13e6242e128fee0eca34968f9f0461c97754d2d7a2df0eb6a49549f835337216"
CONTROL = "WBBE"


def cohort():
    cache = Path(
        os.environ.get(
            "PARTICIPANT_SOURCE_CACHE",
            Path.home() / ".cache/difflab-participant-outcomes",
        )
    )
    cache.mkdir(exist_ok=True, parents=True)
    file = cache / "acbt-walking.xlsx"
    if not file.exists():
        with urlopen(SOURCE, timeout=60) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != SHA256:
            raise ValueError("Unexpected PLOS walking data")
        with NamedTemporaryFile(dir=cache, delete=False) as temp:
            temp.write(content)
        os.replace(temp.name, file)
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Walking data checksum mismatch")
    rows = []
    for sheet, arm in [
        ("expt group (n=25)", "ACBT + WBBE"),
        ("ctrl group (n=26)", CONTROL),
    ]:
        d = (
            pd.read_excel(file, sheet_name=sheet, header=2, engine="openpyxl")
            .dropna(subset=["Participant"])
            .set_index("Participant")
        )
        rows.append(
            pd.DataFrame(
                dict(
                    arm=arm,
                    baseline=d["6MWD pre (m)"],
                    current=d["6MWD pre (m)"],
                    target=350.0,
                    baseline_fev1_fvc=d["FEV1/FVC pre"],
                    final=d["6MWD post (m)"],
                    dyspnea_change=d["D-12-C post"] - d["D-12-C pre"],
                    cat_change=d["CAT post"] - d["CAT pre"],
                )
            )
        )
    return pd.concat(rows)


def extra_endpoints(d, late):
    gain = d.final - d.baseline
    walking = gain.ge(30).astype("boolean").where(gain.notna())
    health_status = d.cat_change.le(-2).astype("boolean").where(d.cat_change.notna())
    return {
        "gain_at_least_30m": walking,
        "gain_at_least_30m_and_cat_improvement_at_least_2": walking & health_status,
    }
