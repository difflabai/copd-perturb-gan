"""Verify the registered interpretation of the original assay after choices are frozen."""

import numpy as np

from iteration_scope import local_imports, require_local

with local_imports():
    import calibration_fit as fit
    from calibration_core import HERE, read
require_local(fit)

SOURCES = [HERE / "bronchial/checks.csv"]


def read_assay(t):
    x = read(SOURCES[0]).set_index("id", verify_integrity=True).loc[t.id].reset_index()
    for k, j in (("name", "name"), ("series", "block"), ("dose_uM", "um")):
        np.testing.assert_array_equal(x[k], t[j])
    if not x.direct_both.equals(x.min_direct.gt(0)) or not x.joint.equals(
        x.direct_both & x.min_pg.gt(0)
    ):
        raise ValueError("Unconfirmed bronchial outcome")
    return x.drop(columns=["name", "series"]).assign(
        target=x.min_direct, outcome=np.where(x.direct_both, "pass", "fail")
    )


def observations(t):
    labels = read_assay(t)
    if (
        set(t.id) != set(labels.id)
        or not labels.id.is_unique
        or not np.isfinite(labels.target).all()
        or not labels.outcome.isin(["pass", "fail", "unknown"]).all()
    ):
        raise ValueError("Lost or missing assessment")
    return labels


if __name__ == "__main__":
    labels = observations(fit.frozen()[0])
    print(labels.outcome.value_counts())
