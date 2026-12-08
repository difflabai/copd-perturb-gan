"""Extract the current trial visits through Dryad's public tabular previews."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
LANDING = "https://datadryad.org/dataset/doi:10.5061/dryad.v41ns1s6c"
FILES = {2: 4065017, 4: 4065016}
LABELS = {
    "Pt-No": "id",
    "Interv/Cont": "arm",
    "Target value": "target",
    "Step(steps)": "steps",
    "CAT(point)": "cat",
    "mMRC(point)": "mmrc",
    "PROMS-D(point)": "promsd",
    "3METs(min)": "moderate_min",
    "Smoking(pack-years)": "pack_years",
    "FEV1%pred(%)": "fev1_pct",
}


def save(d, name, write):
    text = d.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    elif path.read_text() != text:
        raise AssertionError(name)


def fetch(cache, visit):
    key = FILES[visit]
    path = cache / f"public-preview-{key}.txt"
    cache.mkdir(exist_ok=True, parents=True)
    if not path.exists():
        s = requests.Session()
        r = s.get(LANDING, timeout=30)
        r.raise_for_status()
        r = s.get(
            f"https://datadryad.org/data_file/preview/{key}?resource_id=364029",
            headers={
                "Referer": LANDING,
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "text/javascript",
            },
            timeout=30,
        )
        r.raise_for_status()
        path.write_bytes(r.content)
    rows = BeautifulSoup(path.read_bytes(), "html.parser").select("table tr")
    keys = [c.get_text(strip=True) for c in rows[0].select("th,td")]
    values = [[c.get_text(strip=True) for c in r.select("td")] for r in rows[1:]]
    df = pd.DataFrame(
        [r + [None] * (len(keys) - len(r)) for r in values], columns=keys
    ).rename(columns=LABELS)
    cols = [v for v in LABELS.values() if v in df]
    result = df[cols].copy()
    assert result.id.is_unique and result.arm.eq("Interv").all()
    for c in cols[2:]:
        result[c] = pd.to_numeric(result[c].replace("null", np.nan), errors="raise")
    return result


def design():
    before = pd.read_csv(HERE / "baseline.csv").set_index("id")
    after = pd.read_csv(HERE / "six_months.csv").set_index("id")
    d = before.drop(columns="arm").join(
        after.drop(columns="arm"), lsuffix="_pre", rsuffix="_post", how="inner"
    )
    d = d.dropna(subset=["target", "steps_pre", "steps_post"]).sort_index()
    d["gap"] = d.target - d.steps_pre
    d["gain"] = d.steps_post - d.steps_pre
    ids = sorted(
        d.index,
        key=lambda i: hashlib.sha256(("intar-step-v1|" + i).encode()).hexdigest(),
    )
    d["fold"] = pd.Series({i: k % 4 for k, i in enumerate(ids)})
    return d


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for visit, name in [(2, "baseline.csv"), (4, "six_months.csv")]:
        save(fetch(a.cache, visit), name, a.write)
