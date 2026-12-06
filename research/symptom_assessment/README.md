# Does added breathing training relieve breathlessness that limits daily life?

After 90 days, **17/25** completers offered added breathing training improved by at least three Dyspnoea-12 points, compared with **6/26** controls. Only 1/25 versus 0/26 improved by six points. The proportion improving by one grade on the mMRC activity-limitation scale was similar, at 10/25 versus 10/26.

## How much symptom relief was observed?

The Xiamen study assigned 29 people per group to 30 minutes of daily whole-body breathing exercise, with an extra 30 minutes of active-cycle breathing in the intervention group. Four intervention participants and three controls left after one month because scheduling impeded adherence. Only the 51 completers appear in the public file. The study assessed older, independently mobile adults with stable COPD and similar prescribed respiratory medication. Smoking exposure, cessation and adverse events by arm are unavailable for evaluating differences in response or tolerability. [Lai trial and workbook](https://doi.org/10.1371/journal.pone.0349597)

| Dyspnoea-12 improvement | Added training | Comparator | Completer difference (95% CI) | Possible difference among all 58 assigned |
| --- | ---: | ---: | ---: | ---: |
| At least 3 points | 17/25 | 6/26 | +44.9 pp (+17.7 to +64.0) | +27.6 to +51.7 pp |
| At least 6 points | 1/25 | 0/26 | +4.0 pp (−9.3 to +19.5) | −6.9 to +17.2 pp |

The last column assigns the seven missing outcomes in opposite directions and describes missingness alone. The three-point threshold approximates the 2.83-point estimate from a mixed cardiorespiratory outpatient study. A COPD rehabilitation study estimated about six points using change on the St George’s Respiratory Questionnaire as its anchor, with a modest correlation of 0.33. Both are external references and neither was validated as an individual treatment rule in Xiamen. [Ekström et al.](https://pubmed.ncbi.nlm.nih.gov/32512047/) · [Beaumont et al.](https://pubmed.ncbi.nlm.nih.gov/33277761/) · [Calculated differences](contrasts.csv)

Eleven of 15 intervention participants whose mMRC grade did not improve nevertheless reported a three-point Dyspnoea-12 improvement. The corresponding control count was 4/16. Dyspnoea-12 includes physical and emotional aspects of breathing discomfort, while the mMRC grade reflects the activities that provoke it. Training time differed between arms, so the evidence supports a possible benefit of the longer program for breathing discomfort. The data leave its effect on activity limitation uncertain. [Linked responses](linked.csv)

Eligibility required a screening post-bronchodilator FEV₁/FVC below 70%. Six active participants and five controls had a released baseline ratio at or above 70%. The file does not document the bronchodilator timing of these measurements. Among the 40 with a recorded baseline ratio below 70%, 12/19 versus 5/21 reached three points (difference +39.3 percentage points, 95% CI +8.7 to +61.4). This sensitivity analysis cannot verify the original diagnoses or estimate the effect separately in former smokers. Independent randomized evidence in severe stable COPD supports comprehensive respiratory rehabilitation, including improved exercise capacity. It does not isolate the extra breathing technique used in Xiamen. [Xiamen, eligibility and methods](https://pubmed.ncbi.nlm.nih.gov/42258435/) · [Goldstein randomized trial](https://pubmed.ncbi.nlm.nih.gov/7968075/)

## What changed in the earlier walking analyses?

The earlier reports used the 51 workbook participants as the randomized population. We corrected the denominators for all three walking analyses. Twenty-four of 25 assessed intervention participants and 16/26 controls gained 30 metres. Across all 58 assigned participants the possible benefit ranges from **17.2 to 41.4 percentage points**. For a 30-metre walking gain accompanied by a two-point COPD Assessment Test improvement, the observed counts were 17/25 and 4/26. Including the seven withdrawals gives bounds of +34.5 to +58.6 points. The original accuracy measurements cover only participants with a baseline and an observed outcome. [Walking goal and randomized bounds](../functional_followup/clinical_differences.csv) · [Validation population](../functional_transport/arms.csv) · [Walking thresholds](../meaningful_change/contrasts.csv)

## Could the comparator model predict symptoms under active treatment?

The reference set contained 26 comparator completers and all 25 intervention completers were scored. ParticleGAN overpredicted later symptom burden by 2.62 points on average. Applying the comparator’s average change to each active participant’s baseline gave the smallest absolute error. The seven people without released records could not contribute to model training or scoring.

| Method | Mean absolute error | Root mean square error | Mean signed error |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 2.626 | 3.511 | 2.616 |
| ParticleGAN challenger | 2.626 | 3.511 | 2.616 |
| Baseline symptom carried forward | 3.320 | 4.104 | 3.320 |
| Comparator mean | 5.454 | 6.457 | 4.177 |
| Baseline plus mean comparator change | 1.940 | 3.022 | 1.820 |
| Ridge regression | 1.980 | 3.049 | 1.958 |
| Observed-data kernel | 2.315 | 3.325 | 2.271 |

Errors are in the symptom scale’s original units, with positive bias meaning predicted symptoms were worse than measured. Each fit learned from comparator participants with observed follow-up. All forecasts used baseline measurements only. Both settings trained for 3,000 updates with seeds 22 and 251 on ParticleGAN 0.16.2 using the ALZ Unified v17 implementation. The two settings yielded the same predictions here. The trial was public during the analysis. The frozen prediction digests document the order of computation. These forecasts do not estimate a person’s benefit from treatment. [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/c746f857bfe7645f9f15724b2dcc197eaf605208) · [Model evaluation](scores.csv) · [Protocol](PROTOCOL.md)

## Reproduce

Run from the repository root. The preparation script validates the source file and keeps participant records in a local cache. The forecast script uses the comparator-only training table and active-arm baseline table. Set single-threaded BLAS for exact numerical replay.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/symptom_assessment/prepare.py
python -B research/symptom_assessment/train.py freeze
python -B research/symptom_assessment/score.py
python -B research/symptom_assessment/clinical.py
python -B research/verify_formulation.py --check-pypi
```

For a fresh fit, run `train.py fit primary 22` using the same path and repeat for each setting and seed in a separate checkout. The training receipt records training-set hashes, learning-curve measurements, package version, update count and forecast digest.
