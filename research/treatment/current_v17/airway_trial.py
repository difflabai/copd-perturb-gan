"""Read the paired public GSE119314 matrices. Keep changes and identifiers local."""

import csv
import gzip
import re
from itertools import combinations
from math import comb

import numpy as np
import pandas as pd

import airway_data as a
from treated_score import Study

N = 5000
SEED = 20261217
ID = "GSE119314"
UNADJ = "everyone"
ADJ = "chip"
SAMPLE = re.compile(
    r"(\d+)_[A-Z]: (Blood|Sputum)_(Azithromycin|Placebo)_(Pretreatment|Post-treatment)_(M\d+)"
)


def load(geo, hgnc):
    if not __debug__ or any(
        a.cd.stamp(geo / f) != digest for f, digest in a.PINS.items()
    ):
        raise ValueError("Unverified trial data")
    with gzip.open(geo / "GPL10558.annot.gz", "rt") as h:
        n = next(i for i, x in enumerate(h) if x.startswith("ID\t"))
    ann = pd.read_csv(
        geo / "GPL10558.annot.gz",
        sep="\t",
        skiprows=n,
        usecols=["ID", "Gene ID"],
        dtype=str,
        keep_default_na=False,
    )
    probe = ann.loc[ann["Gene ID"].str.fullmatch(r"\d+")].set_index(
        "ID", verify_integrity=True
    )["Gene ID"]
    gene = (probe + "_at").map(a.source.pp.symbols(hgnc)).dropna()
    with gzip.open(geo / f"{ID}_series_matrix.txt.gz", "rt") as h:
        meta = {}
        for r in csv.reader(h, delimiter="\t"):
            if not r:
                continue
            if r[0] in ("!Sample_title", "!Sample_geo_accession"):
                meta[r[0]] = r[1:]
            if r[0] == "!series_matrix_table_begin":
                break
        x = pd.read_csv(
            h, sep="\t", index_col=0, comment="!", float_precision="round_trip"
        )
    if (
        not x.index.is_unique
        or x.columns.tolist() != meta["!Sample_geo_accession"]
        or x.shape[1] != 92
        or not np.isfinite(x).all().all()
    ):
        raise ValueError("Incorrect array matrix")
    pairs = []
    for title in meta["!Sample_title"]:
        m = SAMPLE.fullmatch(title)
        if not m:
            raise ValueError("Unrecognized visit")
        pairs.append(m.groups())
    t = pd.DataFrame(
        pairs, index=x.columns, columns=["chip", "tissue", "arm", "visit", "person"]
    )
    if t.groupby("person").arm.nunique().max() != 1 or t.person.nunique() != 27:
        raise ValueError("Treatment assignment")
    y = x.groupby(x.index.map(gene), sort=True).mean().T
    audit = {
        "assayed": len(x),
        "mapped": int(x.index.isin(gene.index).sum()),
        "symbols": y.shape[1],
        "people": t.person.nunique(),
        "samples": len(t),
    }
    out = {}
    people = []
    for tissue, count in [("Sputum", (11, 13)), ("Blood", (11, 11))]:
        q = t[t.tissue.eq(tissue)].copy()
        q["gsm"] = q.index
        p = q.pivot(
            index=["person", "arm", "chip"], columns="visit", values="gsm"
        ).reset_index()
        if p.person.duplicated().any() or p.isna().any().any() or len(p) * 2 != len(q):
            raise ValueError("Pairing or chip error")
        people.append(set(p.person))
        tx = p.arm.eq("Azithromycin").to_numpy()
        if (
            (tx.sum(), len(tx) - tx.sum()) != count
            or p.chip.nunique() != 4
            or p.groupby("chip").arm.nunique().min() != 2
        ):
            raise ValueError("Unidentified arm or chip")
        diff = y.loc[p["Post-treatment"]].to_numpy() - y.loc[p.Pretreatment].to_numpy()
        out[tissue] = pd.DataFrame(diff, columns=y.columns), tx, p.chip.to_numpy()
    audit["both"] = len(set.intersection(*people))
    if audit["both"] != 19:
        raise ValueError("Overlap")
    return out, audit


def strata(tx, chip):
    if tx.dtype != bool or tx.ndim != 1 or chip.shape != tx.shape:
        raise ValueError("Incorrect assignment")
    for label in np.unique(chip):
        ix = np.flatnonzero(chip == label)
        n = tx[ix].sum()
        if not 0 < n < len(ix):
            raise ValueError("Chip has only one arm")
        yield ix, int(n)


def point(tx, chip):
    w = np.empty(len(tx))
    for ix, n in strata(tx, chip):
        w[ix] = len(ix) / len(tx) * np.where(tx[ix], 1 / n, -1 / (len(ix) - n))
    return w


def weights(tx, chip):
    w = point(tx, chip)
    rng = np.random.default_rng(SEED)
    boot = np.zeros((N, len(tx)))
    leave = np.zeros((len(tx), len(tx)))
    for ix, n in strata(tx, chip):
        for subset in (ix[tx[ix]], ix[~tx[ix]]):
            k = len(subset)
            boot[:, subset] = (
                rng.multinomial(k, np.repeat(1 / k, k), size=N) * w[subset]
            )
    for i in range(len(tx)):
        keep = np.arange(len(tx)) != i
        # Omitting the only person in an arm leaves no within-chip comparison.
        if not (keep & (chip == chip[i]) & (tx == tx[i])).any():
            keep &= chip != chip[i]
        leave[i, keep] = point(tx[keep], chip[keep])
    for v in [w, boot, leave]:
        np.testing.assert_allclose(v.sum(-1), 0, atol=1e-13)
        np.testing.assert_allclose(abs(v).sum(-1), 2, atol=1e-13)
    return w, leave, boot, None


def sums(x, k):
    if k == 0:
        return np.zeros((1, x.shape[1]))
    mask = np.zeros((comb(len(x), k), len(x)))
    rows = np.array(list(combinations(range(len(x)), k)))
    mask[np.arange(len(rows))[:, None], rows] = 1.0
    return mask @ x


def partition(x, tx, chip):
    """Separate labelings into pairs of half sums, one entry per assignment."""
    x = x - x.mean(0)
    blocks = list(strata(tx, chip))
    if len(blocks) == 1:
        h = len(x) // 2
        k = int(tx.sum())
        factor = 1 / k + 1 / (len(x) - k)
        for j in range(max(0, k - len(x) + h), min(k, h) + 1):
            yield sums(x[:h], j) * factor, sums(x[h:], k - j) * factor
        return
    parts = [np.zeros((1, x.shape[1])) for _ in range(2)]
    for ix, n in sorted(blocks, key=lambda t: -comb(len(t[0]), t[1])):
        z = x[ix] - x[ix].mean(0)
        m = sums(z, n) * (len(ix) / len(x)) * (1 / n + 1 / (len(ix) - n))
        j = int(len(parts[0]) > len(parts[1]))
        parts[j] = (parts[j][:, None] + m[None]).reshape(-1, x.shape[1])
    yield tuple(parts)


def exact(x, tx, chip):
    """Two-sided absolute projection. Count ties once without simulating labels."""
    x = np.asarray(x, float)
    if x.ndim != 2 or len(x) != len(tx) or not np.isfinite(x).all():
        raise ValueError("Bad data")
    w = point(tx, chip)
    threshold = np.maximum(
        abs(w @ x) - 1.0e-12 * np.maximum(1, np.max(abs(x), axis=0)), 0
    )
    count = np.zeros(x.shape[1], dtype=np.int64)
    total = 0
    for left, right in partition(x, tx, chip):
        total += len(left) * len(right)
        for i, v in enumerate(threshold):
            if v == 0:
                count[i] += len(left) * len(right)
                continue
            r = np.sort(right[:, i])
            lo = np.searchsorted(r, -v - left[:, i], side="right")
            hi = np.searchsorted(r, v - left[:, i], side="left")
            count[i] += (lo + (len(r) - hi)).sum()
    if (
        total != np.prod([comb(len(i), j) for i, j in strata(tx, chip)])
        or count.min() < 1
        or count.max() > total
    ):
        raise ValueError("Permutation error")
    return count, total


def cases(geo, hgnc):
    archived, audit = load(geo, hgnc)
    for tissue, (x, tx, chip) in archived.items():
        for label, block in [(UNADJ, np.zeros(len(tx), int)), (ADJ, chip)]:
            q = Study(
                ID,
                tissue,
                "original",
                label,
                x,
                int(tx.sum()),
                int((~tx).sum()),
                weights(tx, block),
            )
            yield q, (tx, block), audit
