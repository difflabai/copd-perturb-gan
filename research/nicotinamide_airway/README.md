# Can nasal RNA identify who benefits from nicotinamide riboside in COPD?

**Keep enrollment open if nicotinamide riboside (NR) is tested again.** A model trained on lung-healthy participants predicted that NR would increase nasal CXCL8 expression. Among 32 held-out patients with COPD, the estimated change went the other way. Those the model would have left out showed a larger estimated reduction than those it selected. The trial reported a reduction in sputum IL-8 protein, the product of CXCL8. Whether patients breathe more easily or have fewer exacerbations remains unresolved. [Frozen forecasts](forecasts.csv) · [Published trial](https://doi.org/10.1038/s43587-024-00758-1)

## What the model predicted

The ICON trial randomized 40 former smokers with stable, non-eosinophilic COPD, 20 per arm, to six weeks of oral NR (1 g twice daily) or placebo. A separate randomization included lung-healthy never-smokers. We trained on the 13 lung-healthy people with paired nasal brushes (6 NR, 7 placebo). The models used three baseline measurements of nasal RNA (CXCL8, NMRK1 and a leukocyte-to-epithelial expression ratio). Each model predicted week-six CXCL8 under each assignment. The arm-specific ridge regressions gave equal total weight to observed and ParticleGAN-generated source samples. We froze predictions for all 37 COPD participants with baseline brushes before scoring their follow-up RNA. The published aggregate trial results were already known. Ten baseline COPD NMRK1 measurements fell outside the range of the six healthy NR participants. [Protocol](PROTOCOL.md) · [Prediction commit](https://github.com/difflabai/copd-perturb-gan/commit/c38c33ace315b67b1285aef074d9796b2a5b3161) · [Input ranges](support.csv)

| Six-week forecast | Mean absolute error, log₂ units | Predicted NR minus placebo, log₂ units |
| --- | ---: | ---: |
| Carry each person’s baseline forward | 1.09 | 0 |
| Ridge on observed participants | 1.38 | +0.44 |
| ParticleGAN and ridge | 1.37 | +0.48 |
| Training-arm mean | 1.63 | +1.13 |

The measured between-arm difference in change was **−0.87 log₂ units**. ParticleGAN and ordinary ridge selected the same 18 of 37 participants. Among the 15 selected people with paired brushes, the difference was −0.67, versus −1.04 in the 17 others. The baseline-adjusted interaction was +0.45 (95% CI −1.88 to +2.77). The prespecified accuracy and enrichment requirements both failed. Selecting on high baseline CXCL8 alone gave a larger estimated drop in the selected group, with an uncertain interaction (−1.77, −4.21 to +0.67). Earlier checkpoints and fresh generator draws also lost to carrying baseline forward. The two ALZ settings produced identical saved forecasts at corresponding checkpoints. [Errors](errors.csv) · [Subgroups](enrollment.csv) · [Interactions](interactions.csv)

![Left, assigned-treatment predictions versus observed changes in 32 COPD participants. Right, six- and eighteen-week NR to placebo ratios for nasal RNA and sputum protein.](airway.png)

## What changed with treatment

The week-six ratio of geometric fold changes in nasal CXCL8 (normalized count plus one) was **0.55** (95% CI 0.25–1.19). Housekeeping normalization gave 0.53 (0.25–1.14), and baseline adjustment gave 0.59 (0.27–1.30). Omitting one participant at a time kept the point estimate between 0.50 and 0.66. The frozen marker criterion required the full-cohort upper bound to fall below 0.80. At week 18, twelve weeks after treatment stopped, the paired estimate was 0.82 (0.29–2.37, 28 patients). [Treatment estimates](treatment.csv) · [Individual changes](measured_changes.csv) · [Omission checks](leave_one_out.csv)

Nasal expression fell by at least half in 6/17 NR and 1/15 placebo recipients at week six. Allowing any outcome for the missing participants leaves a difference of **0 to 40 percentage points** across all 40 randomized patients. Only three of the six early NR responders had an 18-week measurement, and two still met the threshold. Paired nasal brushes were available for 32 patients, paired sputum for 22. The released data do not link the two assays within individuals. The published methods name the mm9 reference for human nasal reads. The normalized matrix contains human gene symbols and cannot resolve which reference was actually used. The authors also normalized the samples together before release. [Coverage](coverage.csv) · [Persistence](persistence.csv) · [Source matrix](https://doi.org/10.5061/dryad.d2547d8b5)

## What the trial measured in patients

At six weeks the trial estimated **52.6% lower sputum IL-8** with NR (95% CI 7.6%–75.7% lower). Baseline sputum IL-8 was higher in the NR arm. The main adjusted analysis also favored NR at week 18, while the separate follow-up interval in supplementary Table S1 included equality. Whole-blood NAD+ was 71.6 µM higher at week six (95% CI 52.1–91.1). The FEV1 difference was −0.5 percentage points of predicted (−3.3 to +2.3), and the COPD Assessment Test difference was +2.2 points (−0.5 to +4.8, lower is better). The trial reported 29 adverse events among 26 participants across both cohorts, with no serious events. We found no numerical comparison of one-year exacerbations in the report, supplement or registry. A future treatment decision depends on exacerbations and symptoms, with linked airway assays if the marker is to guide care. [Checked estimates](published.csv) · [Trial supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-024-00758-1/MediaObjects/43587_2024_758_MOESM1_ESM.pdf) · [Registration](https://clinicaltrials.gov/study/NCT04990869)

## Reproduce

Use Python 3.11, Poppler’s `pdftotext` and [requirements.txt](requirements.txt). The fit verifies the latest PyPI wheel against the installed ParticleGAN 0.16.2 source and the exact ALZ Unified v17 settings. Commands run from the repository root. Each of the eight fits checks its weights and saved draws against a fresh 3,000-update fit. The prediction step also restores the generators and samples fresh noise. [ALZ settings](https://github.com/difflabai/alz-perturb-gan/blob/cc407f75bcfd8ca05825405cb35878be5b8b1c95/research/replication_priorities/inputs/formulation.json)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
study=research/nicotinamide_airway
cache=/tmp/copd-icon
python -B "$study/fit.py" "$cache" --jobs 4
python -B "$study/predict.py" "$cache"
python -B "$study/evaluate.py" "$cache"
python -B "$study/clinical.py" "$cache"
python -B "$study/plot.py" "$cache/airway.png"
cmp "$cache/airway.png" "$study/airway.png"
```
