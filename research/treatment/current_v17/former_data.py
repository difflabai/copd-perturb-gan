"""Independent directions for the former-smoker check. All individual rows stay private."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import rankdata

import airway_data as a
import airway_direction as ad
import breathing_predict as bp
import breathing_trial as trial
import lung_data as lung
import treated_score
from control_v21 import read, serialized
from v17 import HERE

OUT = HERE / "former"
STUDY = lung.STUDY
FORMER = "former"
CURRENT = "current"
BOTH = "both"
AIR = a.FIRST
FULL = "original"
EXTERNAL = "without_GSE37147"
OPTIONS = (FULL, EXTERNAL)
MAIN = (STUDY, AIR + "_former")
PANELS = (*MAIN, AIR + "_current", *lung.EXTERNAL)
MODEL = ad.PG
BASES = (ad.RAW, ad.MAP, ad.EVERYONE)
RUNS = ("seed_22", "seed_251")
N = 10487
DRAWS = 5000
SEED = 20261220
PRIMARY = (FORMER, MODEL, "all")
EX = "Ex-smoker"
NOW = "Current-smoker"


@dataclass(frozen=True)
class Cohort:
    name: str
    meta: pd.DataFrame
    values: np.ndarray
    source: str

    def validate(self, n):
        m = self.meta
        if (
            self.values.shape != (n, N)
            or len(m) != n
            or not m.index.is_unique
            or not m.copd.eq(1).all()
            or set(m.male) != {0, 1}
            or not m.fev1_pct.gt(0).all()
            or not np.isfinite(m[["fev1_pct", "age"]]).all().all()
            or not np.isfinite(self.values).all()
            or self.source != (EXTERNAL if self.name.startswith(AIR + "_") else FULL)
        ):
            raise ValueError("Invalid participant set or overlap")

    def scores(self, axes):
        mat = np.stack(list(axes.values())).T
        if (
            mat.shape[0] != N
            or not np.allclose(np.linalg.norm(mat, axis=0), 1)
            or not np.allclose(mat.mean(0), 0)
        ):
            raise ValueError("Invalid directions")
        return rankdata(
            self.values, axis=1, method="average"
        ) @ mat / N, self.values @ mat


def save(name, t, check):
    OUT.mkdir(exist_ok=True)
    p = OUT / (name + ".csv")
    if check:
        if p.read_bytes() != serialized(t):
            raise ValueError("Changed " + name)
    else:
        p.write_bytes(serialized(t))


def sources(option, smoking):
    if option not in OPTIONS or smoking not in ad.SETS:
        raise ValueError("Invalid scope")
    excluded = AIR if option == EXTERNAL else None
    indices = ad.sources(excluded, smoking)
    if not indices or (excluded and any(a.SITES[i] == excluded for i in indices)):
        raise ValueError("Source leakage")
    return indices


def directions(bank, genes, option):
    common, fields = bank
    pos = pd.Index(common).get_indexer(genes)
    if (
        len(pos) != N
        or pos.min() < 0
        or not genes.is_unique
        or set(fields) != set(ad.PREDICTORS)
    ):
        raise ValueError("Missing direction or gene")
    # All existing directions point toward the controls. Reverse once here.
    return {
        (smoke, m, size): -ad.combine(fields[m, size][sources(option, smoke)], pos)
        for smoke in ad.SETS
        for m, size in ad.PREDICTORS
    }


def frozen(folder, disarm):
    bpdata = bp.lock()
    bank = ad.read()
    trials = trial.studies(folder, disarm)
    for q in treated_score.randomized(disarm):
        if q.scale == "original" and q.key == trial.BUD and q.subset in (EX, NOW):
            if (
                q.subset in trials
                or (q.n1, q.n0) != {EX: (10, 10), NOW: (6, 10)}[q.subset]
            ):
                raise ValueError("Changed smoking subgroups")
            trials[q.subset] = q
    if set(trials) != {trial.BUD, trial.FLU, EX, NOW}:
        raise ValueError("Missing inhaler comparison")
    genes = pd.Index(bpdata["genes"])
    for q in trials.values():
        genes = genes.intersection(q.data.columns, sort=False)
    axes = {k: directions(bank, genes, k) for k in OPTIONS}
    # Confirm the same orientation, two seeds, genes and initial study scores.
    earlier = bp.directions(bpdata, genes)
    for smoke, k in ((FORMER, bp.FORMER), (BOTH, bp.AIR)):
        for m, v in zip([MODEL, *BASES[:2], *RUNS], bp.METHODS, strict=True):
            np.testing.assert_allclose(
                axes[FULL][smoke, m, "all"], earlier[k, v], atol=1.0e-12, rtol=1.0e-12
            )
    return genes, axes, trials


def inventory():
    rows = []
    for scope in OPTIONS:
        for smoke in ad.SETS:
            ids = sources(scope, smoke)
            v = read(a.OUT / "people.csv")
            v = v[v.stratum.isin([a.GROUPS[i] for i in ids])]
            if len(v) != 2 * len(ids) or (scope == EXTERNAL and AIR in set(v.series)):
                raise ValueError("Training inventory changed")
            rows.append(
                {
                    "scope": scope,
                    "training": smoke,
                    "studies": " ".join(sorted(set(v.series))),
                    "groups": len(ids),
                    "copd": v[v.copd.eq(1)].n.sum(),
                    "control": v[v.copd.eq(0)].n.sum(),
                }
            )
    return pd.DataFrame(rows)


def airway(src, genes):
    archive = a.inputs(src)
    a.groups(archive)
    seen = set()
    for status, n, sex, count in [(FORMER, 57, 36, 139), (CURRENT, 30, 16, 99)]:
        keys = [b + "_" + status for b in ("followup", "excluded")]
        pairs = [archive[k] for k in keys]
        m = pd.concat([q for q, _ in pairs], verify_integrity=True)
        t = pd.concat([x.loc[:, genes] for _, x in pairs], verify_integrity=True)
        if (
            len(m) != count
            or not m.index.equals(t.index)
            or set(t.index) & seen
            or not m.current.eq(int(status == CURRENT)).all()
            or not m.copd.isin([0, 1]).all()
        ):
            raise ValueError("Incorrect study or duplicate")
        seen.update(t.index)
        keep = m.copd.eq(1)
        if m.loc[keep].male.sum() != sex:
            raise ValueError("Changed target groups")
        cohort = Cohort(
            AIR + "_" + status, m.loc[keep], t.loc[keep].to_numpy(float), EXTERNAL
        )
        cohort.validate(n)
        yield cohort
    if len(seen) != 238:
        raise ValueError("Expected the full external study")


def tissue(raw, other, genes):
    x, m, _, common = lung.table(raw, other)
    if not set(genes) <= set(common):
        raise ValueError("Incomplete lung panel")
    groups = read(lung.ROOT / "groups.csv")
    for k in lung.COHORTS:
        t = m[k].rename(
            columns={"label": "copd", "fev": "fev1_pct", "pack": "pack_years"}
        )
        vals = x[k]
        if not t.index.equals(vals.index) or sum(lung.N[k]) != len(t):
            raise ValueError("Different people")
        ref = groups[groups.source.eq(k) & groups.group.eq(1)].iloc[0]
        keep = t.copd.eq(1) & t.fev1_pct.notna()
        if t.copd.sum() != ref.n:
            raise ValueError("Changed disease group")
        q = Cohort(k, t.loc[keep], vals.loc[keep, genes].to_numpy(float), FULL)
        q.validate(int(ref.n - ref.missing_fev))
        yield q


def later(src, genes, baseline):
    x, c, y, *_ = a.source.pp.load(src)
    if (
        len(y) != 134
        or int(c.copd.sum()) != 49
        or len(x) != len(y)
        or not x.index.equals(c.index)
    ):
        raise ValueError("Wrong longitudinal cohort")
    # The longitudinal loader resets the row index. Restore accessions only
    # after verifying every measurement and all shared covariates in order.
    allmeta, original = a.rep.same_study(src)[0]
    if not allmeta.index.equals(original.index) or len(allmeta) != len(c):
        raise ValueError("Changed follow-up membership")
    np.testing.assert_array_equal(x.to_numpy(), original.loc[:, x.columns].to_numpy())
    np.testing.assert_allclose(
        c[allmeta.columns].to_numpy(float), allmeta.to_numpy(float), equal_nan=True
    )
    c = c.set_axis(allmeta.index, axis=0)
    x = x.set_axis(allmeta.index, axis=0)
    mask = (c.copd.eq(1) & c.current.eq(0)).to_numpy()
    m = c.loc[mask]
    if (
        len(m) != 33
        or baseline.name != MAIN[1]
        or not m.index.isin(baseline.meta.index).all()
        or m.pack_years.isna().any()
        or not np.isfinite(y[mask]).all()
    ):
        raise ValueError("Wrong smoking group or missing slope data")
    i = baseline.meta.index.get_indexer(m.index)
    np.testing.assert_allclose(
        m[baseline.meta.columns].values.astype(float),
        baseline.meta.iloc[i].values.astype(float),
    )
    np.testing.assert_array_equal(
        baseline.values[i], x.loc[mask, genes].to_numpy(float)
    )
    return m, i, -np.asarray(y[mask], float)
