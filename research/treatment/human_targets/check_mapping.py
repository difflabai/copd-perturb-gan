"""Count COPD associations attributed to one unrelated endpoint, with no model or drug filters."""

import argparse

import pandas as pd
import pyarrow.parquet as pq

from resources import HERE, inputs, save

COPD = "MONDO_0005002"
ARR_IDS = {"26.09": "EFO_0004269", "26.12": "MONDO_0007263"}
KEY = "CARDIAC_ARRHYTM"


def files(t, version):
    return inputs(t, december=version == "26.12")


def table(version, name, cols, field=None, values=None):
    f = [(field, "in", list(values))] if field else None
    return pq.read_table(
        files(name, version), columns=cols, filters=f, use_threads=False
    ).to_pandas()


def split(evidence, refs, minimum):
    q = evidence[(evidence.score >= minimum) & evidence.diseaseId.eq(COPD)]
    arr = q[q.studyLocusId.isin(refs)]
    other = q[~q.studyLocusId.isin(refs)]
    affected = set(arr.targetId)
    only = affected - set(other.targetId)
    return {
        "cutoff": minimum,
        "records": len(q),
        "sets": q.studyLocusId.nunique(),
        "targets": q.targetId.nunique(),
        "matched_records": len(arr),
        "matched_sets": arr.studyLocusId.nunique(),
        "matched_targets": len(affected),
        "also_other": len(affected) - len(only),
        "only_this_source": len(only),
        "after_exclusion": other.targetId.nunique(),
    }, only


def audit(version, tag, write):
    arr_id = ARR_IDS[version]
    ids = ["FINNGEN_" + tag + "_" + suffix for suffix in [KEY, "J10_COPD"]]
    s = table(
        version,
        "study",
        [
            "studyId",
            "traitFromSource",
            "traitFromSourceMappedIds",
            "diseaseIds",
            "nCases",
            "nControls",
        ],
        "studyId",
        ids,
    )
    if len(s) != 2 or set(s.studyId) != set(ids):
        raise ValueError("Study IDs")
    for c in ["traitFromSourceMappedIds", "diseaseIds"]:
        s[c] = s[c].map(lambda l: "|".join(sorted(l)))
    s["version"] = version
    print(s.to_string(index=False))
    d = table(version, "disease", ["id", "name", "obsoleteTerms"], "id", [COPD, arr_id])
    assert d.set_index("id").loc[arr_id, "name"].startswith("cardiac")
    assert "EFO_0000341" in d.set_index("id").loc[COPD, "obsoleteTerms"]
    a = table(
        version,
        "credible_set",
        ["studyId", "id", "leadVariantId"]
        if version == "26.12"
        else ["studyId", "studyLocusId", "variantId"],
        "studyId",
        [ids[0]],
    )
    a = a.rename(columns={"id": "studyLocusId", "leadVariantId": "variantId"})
    assert a.studyLocusId.is_unique and len(a) > 0
    qty = table(
        version,
        "evidence_gwas_credible_sets",
        [
            "targetId",
            "diseaseId",
            "score",
            "studyLocusId",
            "resourceScore",
            "qualityControls",
        ],
        "diseaseId",
        [COPD, arr_id],
    )
    assert (
        qty.qualityControls.str.len().sum() == 0
        and (qty.score == qty.resourceScore).all()
    )
    seen = set(a.studyLocusId)
    source = qty[qty.studyLocusId.isin(seen)]
    assert len(source) > 0
    ref = source[source.diseaseId == arr_id]
    matched = source[source.diseaseId == COPD].copy()
    key = ["studyLocusId", "targetId", "score"]
    assert not ref.duplicated(key).any() and not matched.duplicated(key).any()
    matched = matched.merge(
        ref[key].assign(also_cardiac=True), on=key, how="left", validate="one_to_one"
    )
    stats = []
    for x in [0, 0.5, 0.8]:
        counts, only = split(qty, seen, x)
        counts.update(
            version=version,
            study=ids[0],
            source_sets=len(a),
            paired_records=int(matched.loc[matched.score >= x, "also_cardiac"].sum()),
        )
        print(counts)
        stats.append(counts)
        matched["sole_support_at_" + str(int(100 * x))] = matched.targetId.isin(
            only
        ) & (matched.score >= x)
    gene = table(
        version, "target", ["id", "approvedSymbol"], "id", set(matched.targetId)
    )
    m = matched.merge(a, on="studyLocusId", validate="many_to_one").merge(
        gene, left_on="targetId", right_on="id", validate="many_to_one", how="left"
    )
    if m.approvedSymbol.isna().any():
        raise ValueError("Missing gene")
    m = m[
        [
            "approvedSymbol",
            "targetId",
            "score",
            "variantId",
            "studyLocusId",
            "studyId",
            "also_cardiac",
            "sole_support_at_0",
            "sole_support_at_50",
            "sole_support_at_80",
        ]
    ].sort_values(["targetId", "studyLocusId"])
    save(HERE / ("arrhythmia_" + version + ".csv"), m, write)
    return s, pd.DataFrame(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    allresults = [
        audit(version, tag, args.write)
        for version, tag in [("26.09", "R12"), ("26.12", "R12")]
    ]
    for f, what in zip(
        ["study_keys", "mapping_impact"], zip(*allresults, strict=True), strict=True
    ):
        save(HERE / (f + ".csv"), pd.concat(what, ignore_index=True), args.write)
