"""Fetch human single-protein HDAC inhibition records. No ranking or outcomes printed."""

import argparse
import json
import time
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

TARGETS = {
    6: "CHEMBL1865",
    1: "CHEMBL325",
    2: "CHEMBL1937",
    3: "CHEMBL1829",
    8: "CHEMBL3192",
    5: "CHEMBL2563",
}
FIELDS = (
    "activity_id,assay_chembl_id,assay_variant_accession,assay_type,"
    "document_chembl_id,document_year,parent_molecule_chembl_id,molecule_chembl_id,"
    "canonical_smiles,standard_type,standard_relation,standard_value,standard_units,"
    "data_validity_comment,potential_duplicate,bao_label,target_chembl_id"
)
BASE = "https://www.ebi.ac.uk/chembl/api/data/"
PAGE = 1000


def client():
    s = requests.Session()
    retry = Retry(
        total=4, backoff_factor=1.5, status_forcelist=(429, 500, 502, 503, 504)
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s


def collect(s, folder, k):
    folder.mkdir(exist_ok=True, parents=True)
    start = 0
    n = None
    ids = set()
    while n is None or start < n:
        f = folder / f"hdac{k}_{start:06d}.json"
        if f.exists():
            data = json.loads(f.read_text())
        else:
            params = {
                "target_chembl_id": TARGETS[k],
                "standard_type": "IC50",
                "standard_units": "nM",
                "assay_type": "B",
                "only": FIELDS,
                "limit": PAGE,
                "offset": start,
                "order_by": "activity_id",
            }
            result = s.get(BASE + "activity.json", params=params, timeout=(15, 100))
            result.raise_for_status()
            data = result.json()
            temp = f.with_suffix(".tmp")
            temp.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")))
            temp.replace(f)
            time.sleep(0.3)
        if n is None:
            n = data["page_meta"]["total_count"]
        assert n == data["page_meta"]["total_count"]
        rows = data["activities"]
        assert len(rows) > 0
        assert all(r["target_chembl_id"] == TARGETS[k] for r in rows)
        ids.update(r["activity_id"] for r in rows)
        start += len(rows)
        print(f"HDAC{k} {start} / {n}", flush=True)
    assert len(ids) == n == start


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument(
        "--isoforms", type=int, nargs="+", choices=TARGETS, default=list(TARGETS)
    )
    args = p.parse_args()
    session = client()
    errors = []
    for num in args.isoforms:
        try:
            collect(session, args.folder / "hdac", num)
        except (requests.RequestException, ValueError, AssertionError) as exc:
            print("Failed", num, str(exc)[:126], flush=True)
            errors.append(num)
    if errors:
        raise SystemExit("Check inputs for " + str(errors))
