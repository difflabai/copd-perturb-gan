# One cardiac arrhythmia study contributes to COPD evidence in two Open Targets releases

**Request for phenotype review · 12 December 2026.** Should `FINNGEN_R12_CARDIAC_ARRHYTM` carry a COPD label? In [Open Targets 26.12](https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/26.12/output/) this one study is the sole source for **57 of 213 targets** with a direct COPD GWAS credible-set score of at least 0.5. In [26.09](https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/26.09/output/) the count is **63 of 256**. The denominator covers this one evidence type and our cutoff. It excludes other data sources, the overall association score and ontology descendants.

![Removing the arrhythmia study leaves 156 of 213 targets in 26.12 and 193 of 256 in 26.09 at the chosen threshold.](mapping.png)

## Why the distinction matters

A COPD [target screen](README.md) using our lung model and human genetic evidence surfaced **KCND3** and the potassium channel blocker **vernakalant**. The leading evidence maps to the [arrhythmia study](https://r12.risteys.finngen.fi/endpoints/CARDIAC_ARRHYTM) in both releases. The lead variant is `1_111937914_A_C` with a score of 0.813 in [26.09](arrhythmia_26.09.csv) and 0.623 in [26.12](arrhythmia_26.12.csv). The drug's [European indication](https://www.ema.europa.eu/en/medicines/human/EPAR/brinavess) is rapid conversion of recent-onset atrial fibrillation. We dropped the COPD lead. This check cannot determine whether a target has any role in lung biology.

1. **FinnGen** defines [cardiac arrhythmias](https://r12.risteys.finngen.fi/endpoints/CARDIAC_ARRHYTM) with the union of `I9_PAROXTAC`, `I9_AF` and `I9_OTHARR`. The separate [COPD definition](https://r12.risteys.finngen.fi/endpoints/J10_COPD) combines `J10_EMPHYSEMA` and `J10_COPDNAS`. Risteys also links the cardiac endpoint to [EFO_0000341](https://www.ebi.ac.uk/gwas/efotraits/EFO_0000341). We observed the same EFO link on the [R13 page](https://r13.risteys.finngen.fi/endpoints/CARDIAC_ARRHYTM). The analysis below uses R12 in both snapshots.
2. **Ontology** assigns obsolete [EFO_0000341](https://www.ebi.ac.uk/ols4/api/ontologies/efo/terms?obo_id=EFO:0000341) to chronic obstructive pulmonary disease, now `MONDO_0005002`. The [cardiac term](https://www.ebi.ac.uk/ols4/api/ontologies/efo/terms?obo_id=EFO:0004269) maps to `EFO_0004269` in September and `MONDO_0007263` in December.
3. **Open Targets** lists both disease identifiers on the cardiac study. Its [study record](study_keys.csv) has 92,926 cases and 288,216 controls. The COPD study has 24,138 cases and 409,070 controls. These are the counts in Open Targets. Recruitment and quality filters can change the numbers shown elsewhere.
4. **Check of paired records.** All 114 cardiac credible sets contribute COPD evidence in each snapshot. Each of the 238 September and 306 December matching COPD rows has a cardiac row with the same target, study locus and score. We cannot tell which stage of curation produced the dual assignment.

## Sensitivity to the evidence threshold

The [Open Targets documentation](https://platform-docs.opentargets.org/gentropy/locus-to-gene-l2g) explains locus-to-gene scoring. We applied our own thresholds to `evidence_gwas_credible_sets.score`, which matched `resourceScore`. The underlying association data change between releases. These are two checks of the mapping in overlapping data.

| Release | Minimum score | Targets before | Any qualifying cardiac-study row | Only that study | Targets after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 26.09 | Any published row | 812 | 218 | 208 | 604 |
| 26.09 | 0.5 | 256 | 66 | 63 | 193 |
| 26.09 | 0.8 | 100 | 27 | 27 | 73 |
| 26.12 | Any published row | 956 | 275 | 265 | 691 |
| 26.12 | 0.5 | 213 | 58 | 57 | 156 |
| 26.12 | 0.8 | 44 | 11 | 11 | 33 |

**Interim handling.** In a COPD screen, exclude that study ID from the COPD evidence join and retain every other study, including the dedicated COPD endpoint. Retain the cardiac assignment. Preserve the unfiltered comparison. Investigate individual phenotypes before assigning a therapeutic mechanism. The numbers here count targets with no remaining qualifying row. They do not estimate false-positive rates in Open Targets.

## Reproduce without any trained models

Use the release links above. Download the Parquet files from `study/`, `credible_set/` and `evidence_gwas_credible_sets/` into the same subdirectories under each release. From that release directory, run [September SQL](mapping.sql) or [December SQL](mapping_december.sql) with DuckDB 1.4.4. The name of the locus key changed in December. Each query returns the study records and then the counts. No patient rows, transcriptomes, GPU or model weights are required.

The independent [Python check](check_mapping.py) also verifies the ontology and matching cardiac records. Set `TARGETS` and `DECEMBER` to different empty download directories. In this directory with [pinned dependencies](../requirements.txt), run the following.

```sh
python -B resources.py --with-loci
python -B resources.py --december
python -B check_mapping.py
python -B plot_mapping.py
```

[Counts and record totals](mapping_impact.csv) · [26.09 file hashes](inputs.sha256) · [26.12 file hashes](december.sha256) · [Message for the data curators](share.md)
