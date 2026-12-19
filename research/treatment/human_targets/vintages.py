"""Keep both ParticleGAN screens fixed and check the phenotype behind every GWAS match."""

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from benchmark import frozen, projected
from check_mapping import files
from clinical import approved_mechanisms, novel
from genetics import combine
from provenance import flat, narrow
from rank_targets import PANEL_RELEASE, VERSION, configuration
from resources import PROJECTS, TRAITS, cli, folder, save, sha

DEC = "26.12"
CARDIAC = "FINNGEN_R12_CARDIAC_ARRHYTM"


def original(study):
    root = folder(study)
    for m in pd.read_csv(root / "model_inputs.csv").itertuples():
        if (
            m.release != PANEL_RELEASE
            or m.recipe != "unified_v17"
            or sha(root.parent / m.file) != m.sha256
        ):
            raise ValueError("Changed model inputs")
    d = frozen(study, 1)
    t = pd.read_csv(
        root / "source_traits.csv.gz",
        keep_default_na=False,
        float_precision="round_trip",
    )
    t = t[t.trait.eq("disease")].copy()
    if not t.diseaseId.eq(TRAITS[study]).all():
        raise ValueError("Direct ontology only")
    for col in ["nCases", "nControls"]:
        t[col] = pd.to_numeric(t[col].replace("", np.nan))
    np.testing.assert_array_equal(narrow(study, t), t.narrow_label)
    pd.testing.assert_frame_equal(combine(frozen(study, 0), t), d, check_exact=True)
    return d, t


def table(version, name, cols, field, values):
    data = pq.read_table(
        files(name, version),
        columns=cols,
        filters=[(field, "in", list(values))],
        use_threads=False,
    )
    # December stores studyType as a uint8-indexed dictionary, incompatible
    # with pandas categorical codes. Expand to the original type first.
    for i, col in enumerate(data.schema):
        if pa.types.is_dictionary(col.type):
            data = data.set_column(
                i, col.name, data.column(i).cast(col.type.value_type)
            )
    return data.to_pandas()


def december(targets):
    cols = ["id", "approvedSymbol"]
    labels = (
        table(DEC, "target", cols, "id", targets)
        .set_index("id", verify_integrity=True)
        .approvedSymbol
    )
    e = table(
        DEC,
        "evidence_gwas_credible_sets",
        [
            "targetId",
            "diseaseId",
            "studyLocusId",
            "score",
            "resourceScore",
            "qualityControls",
        ],
        "diseaseId",
        TRAITS.values(),
    )
    e = e[e.targetId.isin(targets)]
    if (
        e.qualityControls.str.len().any()
        or not e.score.between(0, 1).all()
        or not e.score.eq(e.resourceScore).all()
    ):
        raise ValueError("December GWAS quality or score")
    e = e.drop(columns=["qualityControls", "resourceScore"])
    a = table(
        DEC,
        "credible_set",
        ["id", "studyId", "leadVariantId", "studyType", "qualityControls"],
        "id",
        e.studyLocusId.unique(),
    )
    if set(e.studyLocusId) != set(a.id) or not a.studyType.eq("gwas").all():
        raise ValueError("December set resolution")
    a["locus_flags"] = a.pop("qualityControls").map(flat)
    t = table(
        DEC,
        "study",
        [
            "studyId",
            "traitFromSource",
            "diseaseIds",
            "nCases",
            "nControls",
            "projectId",
            "pubmedId",
            "qualityControls",
        ],
        "studyId",
        a.studyId.unique(),
    )
    if set(t.studyId) != set(a.studyId):
        raise ValueError("December study resolution")
    for c in ["diseaseIds", "qualityControls"]:
        t[c] = t[c].map(flat)
    a = a.rename(columns={"id": "studyLocusId", "leadVariantId": "variantId"})
    out = e.merge(a, on="studyLocusId", validate="many_to_one").merge(
        t, on="studyId", validate="many_to_one"
    )
    return labels, out.rename(columns={"studyLocusId": "ref"}).assign(trait="disease")


def measure(study, data, start, later, labels):
    x = data[
        [
            "target",
            "gene",
            "lead",
            "change_direct",
            "change_conditional",
            "change_separate",
            "google",
        ]
    ].copy()
    x["dec_symbol"] = x.target.map(labels).fillna("")
    x["same_symbol"] = x.gene.eq(x.dec_symbol)
    for tag, t in (("sep", start), ("dec", later)):
        ok = (
            ~t.studyId.eq(CARDIAC)
            if study == "copd"
            else pd.Series(True, index=t.index)
        )
        for mode, y in [
            ("all", t),
            ("filtered", t[ok]),
            ("narrow", t[t.narrow_label & ok]),
        ]:
            x[tag + "_" + mode] = x.target.map(
                y.groupby("targetId").score.max()
            ).fillna(0)
        for cutoff in [0.5, 0.8]:
            a = t[t.narrow_label & ok & t.score.ge(cutoff)]
            for col, field in [("studyId", "studies"), ("variantId", "variants")]:
                hits = a.groupby("targetId")[col].agg(
                    lambda z: "|".join(sorted(set(z)))
                )
                x[f"{tag}_{field}_{int(cutoff * 10)}"] = x.target.map(hits).fillna("")
    for cutoff in [0.5, 0.8]:
        j = str(int(cutoff * 10))
        x["both_" + j] = (
            x.same_symbol & x.sep_narrow.ge(cutoff) & x.dec_narrow.ge(cutoff)
        )
        for k in ["studies", "variants"]:
            x["shared_" + k + "_" + j] = [
                len((set(a.split("|")) & set(b.split("|"))) - {""})
                for a, b in zip(
                    x["sep_" + k + "_" + j], x["dec_" + k + "_" + j], strict=True
                )
            ]
    return x


def counts(x):
    records = []
    for a in [0.5, 0.8]:
        for c in ["all", "filtered", "narrow"]:
            u = x["sep_" + c].ge(a)
            v = x["dec_" + c].ge(a)
            both = x[u & v & x.same_symbol]
            records.append(
                {
                    "scope": c,
                    "threshold": a,
                    "eligible": len(x),
                    "sep": u.sum(),
                    "dec": v.sum(),
                    "sep_only": (u & ~v).sum(),
                    "dec_only": (v & ~u).sum(),
                    "shared": (u & v).sum(),
                    "shared_same_name": len(both),
                    "shared_study": both["shared_studies_" + str(int(a * 10))]
                    .gt(0)
                    .sum()
                    if c == "narrow"
                    else np.nan,
                }
            )
    return pd.DataFrame(records)


def review(study, d, t, labels, ev, meds, write):
    root = folder(study)
    y = ev[ev.targetId.isin(d.target) & ev.diseaseId.eq(TRAITS[study])].copy()
    y["gene"] = y.targetId.map(labels)
    y["narrow_label"] = narrow(study, y)
    save(
        root / "december_sources.csv.gz",
        y.sort_values(["targetId", "ref", "studyId"]),
        write,
    )
    drug = pd.read_csv(root / "clinical_evidence.csv.gz", keep_default_na=False)
    x = measure(study, d, t, y, labels)
    original_hits = pd.read_csv(root / "investigate.csv", keep_default_na=False)
    if set(zip(original_hits.target, original_hits.drug, strict=True)) != set(
        novel(d, drug, meds)[["target", "drug"]].itertuples(index=False, name=None)
    ):
        raise ValueError("Original follow-up changed")
    x["original_investigation"] = x.target.isin(original_hits.target)
    x["clinical_record"] = x.target.isin(drug.targetId)
    x["approved_mechanism"] = x.target.isin(meds.target)
    x["trace"] = x.both_5 & x.approved_mechanism & ~x.clinical_record
    current = x[x.trace].merge(meds, on="target", validate="one_to_many")
    current["parent"] = current.parentId.fillna(current.drug)
    save(root / "two_releases.csv.gz", x, write)
    save(
        root / "trace.csv",
        current.sort_values(
            ["gene", "parent", "drug", "actionType", "mechanismOfAction"]
        ),
        write,
    )
    total = counts(x)
    save(root / "scope.csv", total, write)
    slots = []
    for r in [0, 1]:
        stage = frozen(study, r)
        for method, genes in projected(stage, r).items():
            z = x.set_index("gene").loc[genes]
            slots.append(counts(z).assign(round=r + 1, method=method))
    save(root / "fixed_lists.csv", pd.concat(slots, ignore_index=True), write)
    print(study, "same name", x.same_symbol.sum(), len(x))
    print(total.to_string(index=False))
    print(
        "retained",
        sorted(x.loc[x.both_5, "gene"]),
        "trace",
        current[["gene", "name"]].drop_duplicates().values.tolist(),
    )


def run(write):
    if configuration()["recipe"] != "unified_v17" or VERSION != "0.19.0":
        raise ValueError("Expected ALZ settings")
    inputs = {s: original(s) for s in PROJECTS}
    ids = set().union(*(set(x.target) for x, _ in inputs.values()))
    labels, e = december(sorted(ids))
    meds = approved_mechanisms()
    for s, (d, t) in inputs.items():
        review(s, d, t, labels, e, meds, write)


if __name__ == "__main__":
    run(cli(__doc__))
