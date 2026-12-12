# Lower ALDH2 in basal cells does not generalize to the whole lung

**Keep disulfiram off the shortlist.** The [genetic link](../VINTAGES.md) fails to tell us which drug action would help. In four groups of held donors, the separate ParticleGAN 0.18.0 model and the measured training average both anticipated a small reduction in basal-cell RNA with COPD. Type II alveolar cells pointed the other way in the external comparison. Neither result establishes enzyme activity.

## What happened in people with a smoking history?

The [original decision rule](PROTOCOL.md) required eligible basal cells in both groups. Among the [GSE136831 donors](atlas_eligibility.csv) with at least five cells of each prespecified type we had six COPD donors with recorded smoking exposure and **zero** exposed controls. The primary comparison is unavailable. Including people regardless of smoking history yields seven COPD donors and six controls, with a basal gap of −0.097 (descriptive 95% bootstrap interval −0.330 to +0.156). In [GSE171541](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171541), two COPD and two control donors gave an alveolar gap of +0.061. Both are log1p counts per 10,000, with different aggregation in the two studies. The first uses aggregated counts per donor and cell type. The second averages log expression over cells within donors.

We specified a [separate analysis](BRUSHINGS.md) after finding the missing controls. [GSE37147](../../decline/DATA.md) records both baseline smoking status and subsequent lung function in 134 people. These bronchial brushings contain mixed cell populations. Baseline smoking history and severity cannot account for all differences in composition, medication and follow-up.

| [ALDH2 in bronchial brushings](brushing.csv) | COPD | Controls | Mean RNA gap (95% bootstrap range) | Adjusted gap |
| --- | ---: | ---: | ---: | ---: |
| Former smokers | 33 | 42 | −0.086 (−0.173 to −0.001) | −0.097 |
| Current smokers | 16 | 43 | −0.070 (−0.208 to +0.081) | −0.077 |
| Both groups | 49 | 85 | −0.063 (−0.135 to +0.012) | −0.087 |

Gaps are COPD minus control on the deposited array scale. The interval in former smokers barely excludes zero. The other two include zero. The consistency criterion failed. [Covariates and fixed analysis](BRUSHINGS.md) · [Signs of all four genes](direction.csv)

## Does the score help predict loss of lung function?

The four-gene basal score tracked faster decline in 47 of the 50 outer training fits. In 49 held COPD participants it gave a root mean squared error of **47.23 mL/year** compared with **46.81** for clinical variables alone. The relative change in squared error was 1.8% worse (paired range from 4.7% better to 9.3% worse). Repeated folds reuse people. These descriptive intervals resample their average errors without refitting. The primary rule missed its threshold against the clinical controls and failed to beat the direct and empirical scores. All three predicted the same number of correct gene directions in both smoking strata.

* In former smokers with COPD, error was 40.53 versus 39.95 mL/year for clinical features. In current smokers it was 58.67 versus 58.48.
* In [held basal arrays](checks.csv), the separate model got 11 of 16 signs right across the four genes, the same as the direct mean. Predicting zero had lower squared error. In held AT2 cells, empirical reconstruction beat the separate model. In the second AT2 study the direct mean got 4 of 4 signs right and ParticleGAN got 3 of 4.
* In [eight quercetin pairs](pairs.csv), five had higher ALDH2. The mean shift of +0.272 crossed the non-COPD average and ended farther away. The short Google CellGemma forecast was zero at ALDH2, the long one positive in three of the four held groups. [Seven controls were reused](../../basal/REUSE.md). Gene changes alone cannot show lung repair.
* Across [63 score and exposure comparisons](biopsies.csv), none survived Holm correction. The six-month fluticasone comparison had a higher basal score change than placebo (+0.856 baseline SD, nominal P 0.0099, adjusted P 0.593). Removing TGFB2 left +0.037 in the original units. This is a selected biopsy signal with incomplete follow-up, without a linked clinical effect. Do not use it to infer treatment benefit or harm.

[Case differences and held predictions](by_gene.csv) · [Coverage](coverage.csv) · [Expression weights](weights.csv) · [Slope fits](slopes.csv) · [Held errors and learning curves](clinical_error.csv) · [Comparisons](clinical_difference.csv) · [Tissue decision](decision.csv) · [Progression decision](progression.csv)

## Reproduce

Use [the study packages](../../requirements.txt), [processed lung data](../../trial_effects/AT2_CHECK.md), [basal arrays](../../basal/README.md), [brushing data](../../decline/DATA.md) and [bronchial biopsy files](../../bronchial/README.md). Place cached arrays and biopsy inputs in `DATA`. Place the [rebuilt atlas files](../../cilia/README.md) in its `cilia` subdirectory. [File hashes](inputs_sha.csv) cover the uncompressed tables. The replay checks the biological tables, including normalized values, and the source hashes in the earlier scripts. The shared trial module expects a path for `TRIALS` but this check does not read trial results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export TRIALS="$DATA/registry"
python -B airway.py "$DATA" "$PROCESSED"
python -B brushing.py "$DATA"
python -B -m unittest test_airway
```
