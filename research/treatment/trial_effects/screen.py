"""Replay the trial selection from protocol metadata without any individual or comparison outcomes."""

import json

import pandas as pd

from registry import PROJECTS, ROOT, cli, frame, manifests, save, therapy

# Manual review of the primary protocol measures per family. Values are ClinicalTrials.gov identifiers.
REVIEW = {
    "copd": {
        "rate": "01966107 03615040 04053634 01227278 03930732 04456673 03546907 01448850 02105948 04133909 01443845 01329029 04039113",
        "fev1": "00363896 00358436 01023516 00690482 00860938 04542057 04535986 01005901 01566604 01709864 01715298 00624286 01072448 01068600 01778062 05046795 00297115 00297102 00313209 00424268 01313494 00874497 00523991 01483625 00430300 02184611 02257372 01387230 00606684",
    },
    "osteo": {
        "fracture": "00089791 01575834 00439647",
        "density": "03512262 02014467 00397839 01120600 00885170 01803607 00619957 02186171 00433160 00718861",
    },
    "alz": {
        "global": "05310071 02670083 03114657 03444870 03443973 04437511",
        "cognition": "02080364 00676143 00930059 00679627 02006654 01767909 01117948 00322153 00857649 03402659 01712074 05267535 01428453 00762411 03828747 04994483 01900665 04770220",
    },
}
# One-based. First eligible primary except where a baseline, a biomarker or a narrower stratum comes first.
ORDINAL = {
    "01023516": 2,
    "00930059": 2,
    "01428453": 4,
    "04053634": 2,
    "02105948": 2,
    "00857649": 2,
}
SNAPSHOT = {"apiVersion": "2.0.5", "dataTimestamp": "2026-12-11T10:00:07"}
EXPECTED = {
    "copd": (821, 466, 59, 21),
    "osteo": (301, 120, 16, 8),
    "alz": (475, 198, 38, 21),
}


def criteria(x, links):
    if set(x) - {"hasResults", "protocolSection"}:
        raise ValueError("Not a protocol-only response")
    p = x["protocolSection"]
    d = p.get("designModule", {})
    info = d.get("designInfo", {})
    n = d.get("enrollmentInfo", {}).get("count", 0)
    mask = info.get("maskingInfo", {}).get("masking", "UNKNOWN")
    a = p.get("armsInterventionsModule", {}).get("armGroups", [])
    placebo = sum(
        g.get("type") == "PLACEBO_COMPARATOR" or "placebo" in g.get("label", "").lower()
        for g in a
    )
    filters = [
        (x.get("hasResults", False), "no_results"),
        (
            d.get("studyType") == "INTERVENTIONAL"
            and info.get("allocation") == "RANDOMIZED"
            and info.get("interventionModel") == "PARALLEL",
            "design",
        ),
        (len(a) == 2 and placebo == 1, "arms"),
        (links.parent.nunique() == 1, "multiple_mapped_drugs"),
        (mask in ["DOUBLE", "TRIPLE", "QUADRUPLE"], "masking"),
        (n >= 80, "enrollment"),
    ]
    return next((label for ok, label in filters if not ok), "review"), int(n), mask


def endpoints(s):
    ids = {}
    for label, keys in REVIEW[s].items():
        for key in keys.split():
            if "NCT" + key in ids:
                raise ValueError("Duplicate endpoint")
            ids["NCT" + key] = (label, ORDINAL.get(key, 1))
    return ids


def reviewed(s, d, m):
    incl = endpoints(s)
    rows = []
    for n, g in d.groupby("trial", sort=True):
        x = json.loads((ROOT / "protocol" / (n + ".json")).read_text())
        status, size, mask = criteria(x, g)
        if status == "review":
            family, index = incl.get(n, ("", 0))
            if index:
                p = x["protocolSection"]["outcomesModule"]["primaryOutcomes"]
                if not 1 <= index <= len(p):
                    raise ValueError("Endpoint index")
                status = "eligible"
            else:
                status = "other_endpoint_or_period"
            rows.append(
                {
                    "trial": n,
                    "parent": g.parent.iloc[0],
                    "name": "|".join(sorted(g.name.unique())),
                    "enrolled": size,
                    "mask": mask,
                    "family": family,
                    "primary_ordinal": index,
                    "status": status,
                }
            )
        m.loc[m.trial == n, "screen"] = status
    t = pd.DataFrame(rows)
    if set(t[t.status == "eligible"].trial) != set(incl):
        raise ValueError("Screen disagreement")
    t.loc[t.status == "eligible", "status"] = "smaller_eligible"
    keep = (
        t[t.status == "smaller_eligible"]
        .sort_values(["enrolled", "trial"], ascending=[False, True])
        .drop_duplicates("parent")
    )
    t.loc[keep.index, "status"] = "selected"
    m["screen"] = m.trial.map(t.set_index("trial").status).fillna(m.screen)
    return t, m


def screen(s, d, write):
    base = therapy(s)
    m = manifests(d.trial, ROOT / "protocol")
    if m.sha256.isna().any():
        raise ValueError("Missing protocol")
    m["processed"] = SNAPSHOT["dataTimestamp"]
    t, m = reviewed(s, d, m)
    counts = (
        len(m),
        int(m.results_posted.sum()),
        len(t),
        int(t.status.eq("selected").sum()),
    )
    print(s, counts, m.screen.value_counts().to_dict())
    if counts != EXPECTED[s] or m.screen.isna().any():
        raise ValueError("Changed trial design")
    save(base / "protocol_hashes.csv.gz", m, write)
    save(base / "screen.csv", t, write)
    selected = t[t.status == "selected"].copy()
    targets = d[d.trial.isin(selected.trial)]
    save(base / "trial_links.csv", targets, write)
    return selected, targets


def all_panels(write=False):
    if json.loads((ROOT / "protocol_version.json").read_text()) != SNAPSHOT:
        raise ValueError(
            "Unmatched ClinicalTrials.gov processing timestamp. Use the protocol snapshot or replay from the committed screen."
        )
    d = frame()
    for s in PROJECTS:
        screen(s, d[d.project.eq(s)], write)


if __name__ == "__main__":
    all_panels(cli(__doc__))
