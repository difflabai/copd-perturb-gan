# Do the lung RNA candidates suppress A549 cell abundance?

Four of seven compounds with a favorable measured A549 RNA direction in both COPD comparisons also halved A549 cell abundance. The strict molecular match for daptomycin remains unresolved. The held-out ALZ v17 forecast had higher mean error than the other-tissue median.

Of 35 ingredients with both measured A549 RNA signature scores and a primary A549 abundance measurement, seven shifted toward the smoking-control profile on both RNA comparisons. Four of those seven also reduced A549 abundance by at least half at 2.5 µM: dasatinib, albendazole, selumetinib and belinostat. RNA and PRISM were separate experiments with different exposure conditions. A positive RNA direction alongside loss of cells warrants measuring epithelial function and cell number together. This analysis adds no COPD donors. [Matched RNA and abundance](rna_comparison.csv) · [Original lung screen](../../results/expanded/screen_ranks.csv)

Eight of the eighteen repeated RNA candidates had strict primary A549 measurements. The leading repeat signal, daptomycin, has a near match by name. Its PubChem and project structure shares the connectivity of the Broad sample, but the stereochemical identifiers differ. The sample labeled daptomycin gave +0.45 log2 abundance at 2.5 µM in A549, with no same-name secondary measurement. An authenticated sample and a function assay in damaged human alveolar cells are still needed before treating this as evidence on the ranked ingredient. [Candidate panel](panel.csv) · [Broad sample records](name_records.csv) · [Identity audit](registry.json)

A549 was the only available one of the two original RNA assay lines. HCC515 was absent from the PRISM line metadata. Of three reserved A549 half-abundance events, the v17 primary flagged all three with one false flag. The direct other-tissue median had lower overall error, 0.314 versus 0.330. In 28 reserved parents with a same-dose secondary measurement, repeating the primary A549 value gave error 0.518, the direct other-tissue median gave 0.523 and v17 gave 0.617. These results favor checking direct measurements before interpolating an unmeasured drug. [Secondary screen comparison](secondary_scores.csv)

Amlexanox is a functional reference outside the 355-ingredient screen. Costa and colleagues reported increased formation of mouse lung epithelial organoids and better lung compliance with less structural damage when treatment began before elastase exposure. The separate PRISM sample named amlexanox gave +0.18 log2 in A549. The published mouse outcome supports a post-injury test in COPD-donor tissue with barrier or epithelial function and viability measured together. It does not establish repair after existing human lung injury. [Mouse organoid and emphysema study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8965750/) · [Broad sample record](name_records.csv)

## Predicting the held-out measurement

Training used 130 distinct chemical parents. The frozen test used 64 other parents in 41 chemical groups. The comparison file includes paired 95% percentile intervals from resampling those groups. These intervals condition on the existing training set. [Held-out predictions and observations](scored.csv) · [Errors, precision and sensitivity](comparison.csv)

| Method | Mean absolute error, log2 units | True flags | False flags | Missed flags |
| --- | ---: | ---: | ---: | ---: |
| Development median | 0.410 | 0 | 0 | 3 |
| Other-tissue median unchanged | 0.314 | 3 | 2 | 0 |
| Ridge | 0.333 | 3 | 2 | 0 |
| 15 nearest measured inputs | 0.331 | 3 | 1 | 0 |
| ALZ v17 primary | 0.330 | 3 | 1 | 0 |
| ALZ v17 challenger | 0.330 | 3 | 1 | 0 |

The Broad PRISM study used barcodes to track relative abundance of pooled human cancer cell lines after drug exposure. A lower barcode signal can reflect slower proliferation or cell loss. We used the published replicate-collapsed measurements at exactly 2.5 µM and excluded lines that failed identity checks. The input for each drug was its median response across at least 100 lines outside the target tissue. [Broad study and datasets](https://depmap.org/repurposing/) · [Pinned release](https://doi.org/10.6084/m9.figshare.9393293.v4)

## Reproduction

Each of the four fits uses ParticleGAN 0.16.2, the same Unified v17 primary and challenger settings as the ALZ reference, 3,000 updates and seeds 22 and 251. Each compound contributes one measured pair. The fits estimate their joint distribution, and apply the same local-median readout as the functional-transfer study. Within each seed the two variant settings produced identical generator, critic and prior weights and identical forecasts in this one-condition experiment. The second configuration therefore provides no independent corroboration. [ALZ formulation](../patient_outcomes/formulation.json) · [Checkpoint receipts and development learning curves](fits/) · [Study rules](PROTOCOL.md)

From the repository root in Python 3.11, the following commands verify the release and reproduce the forecasts and scores. The forecast command reads only development measurements, withheld inputs, weights and their receipts. The scoring command joins the outcomes. To regenerate the source-derived CSVs separately, supply a cache directory to the extraction command. It verifies the hashes of the original catalog inputs and the PRISM downloads. [Source manifest](sources.json) · [Complete catalogue coverage](coverage.csv)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt rdkit==2025.9.6
python research/verify_formulation.py --check-pypi
python research/molecular_counterscreen/model.py freeze
python research/molecular_counterscreen/score.py
python research/molecular_counterscreen/extract.py /tmp/prism-19q4 --out /tmp/prism-rebuilt
python research/molecular_counterscreen/names.py /tmp/prism-19q4 --out /tmp/prism-rebuilt/name_records.csv
```

For a fresh fit in a separate checkout, run `model.py fit VARIANT SEED` in this directory for each of the two variants and seeds before running `model.py freeze`.
