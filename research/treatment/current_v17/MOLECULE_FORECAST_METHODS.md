# Checking the contribution of the molecule

22 December 2026 · [What we found](MOLECULE_FORECAST.md) · [Prespecified comparison](https://github.com/difflabai/copd-perturb-gan/blob/d5ae80495818ed997f518265e653cfc8f067714d/research/treatment/current_v17/MOLECULE_FORECAST_PLAN.md) · [Saved forecasts](https://github.com/difflabai/copd-perturb-gan/blob/b50bee96ed854c0146733c5e09cf6ed4e96d3baf/research/treatment/current_v17/molecule_forecast/forecasts.csv)

## What was measured?

We estimated the difference in St George’s Respiratory Questionnaire score from the difference in pre-dose or trough FEV₁ in mL. Positive numbers favor the study drug after reversing the sign of the survey difference. We used the [paired measurements](linked/pairs.csv) at the designated visit for each comparison. Different visits, doses and background treatment limit generalization. These are differences between groups. They cannot identify individual responders or show that a drug repaired lung damage.

We found scores for 40 of 47 comparisons and 14 of 20 drugs. All [seven unmatched comparisons](molecule_forecast/unmatched.csv) involved antibodies. Four groups of families left 10 or 11 drugs available to train each model. The group with glycopyrronium contained half the comparisons. The [separate powder test](MATCHED_EVIDENCE_METHODS.md) used two comparisons, a different training set and airflow alone. GLOW7 appears in both. We used the [registry figures](https://clinicaltrials.gov/study/NCT01566604?tab=results) of 1.195 and 1.059 L, a difference of 136 mL after rounding. The [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4293291/) reports a difference of 137 mL for the full analysis and 136 mL for the analysis restricted to people following the protocol. We did not switch populations.

## What worked?

Average absolute error in survey points, weighting each medicine equally. Lower is better.

| Inputs and method | Error |
|---|---:|
| Airflow alone, straight line | 1.433 |
| Average of similar measured trials by airflow | 1.511 |
| Airflow alone, ParticleGAN | 1.750 |
| Add CellGemma with generated tissue | 1.750 |
| Add CellGemma with measured tissue | 1.965 |
| Add CellGemma with compressed tissue | 1.892 |
| Rotate the scores among training drugs | 1.825 |
| Expect no benefit | 2.289 |

The combined estimate was worse than the line by 0.318 points (95% family resampling range −0.436 to +0.949). It was worse on both seeds. Across nine glycopyrronium comparisons the average misses were 1.83 and 1.19 respectively. Compared with using measured tissue in the combined model, the difference was −0.215 (−0.495 to −0.017). That was the only one of 13 required checks it passed. Removing the score from ParticleGAN changed the error by less than 0.001 and the preferred version differed between seeds.

The main model’s error went from 2.282 at initialization to 2.224 at 750 steps, 1.776 at 1,500 and 1.750 at 3,000. The two runs ended at 1.745 and 1.761. The average signed error was −0.812. Halving the number of training drugs raised the error to 2.008. In 11 of 40 comparisons an input exceeded the training range. Training noise reduced error to 1.490 with airflow alone and 1.452 with both inputs.

**The promising early result [did not hold up across eight new runs](FORECAST_STABILITY.md).** Fitting a straight line to ParticleGAN’s generated examples gave 1.299 with both inputs and 1.404 with airflow alone. The combined line was 9.3% better than the simple airflow line through real examples. It beat that line for ten drugs, but lost on one of the two seeds. Compressed tissue gave 1.294 with the same calculation. These are secondary estimates. They do not meet our threshold for replacing the simple rule.

## How we linked the two models

The [input panel](molecule_forecast/queries.csv) contains 40 comparisons of 14 drugs, in six families. Previous publications, clinical results and earlier errors were known. We committed the analysis plan, kept all studies of each drug family out of its fit and saved all predictions before scoring. This is a retrospective check. An omitted family during scoring uses the same trained models. Folds share training data.

1. **Ask for a drug response.** Use [the original tissue profiles](RELEASE.md), reproduced with ParticleGAN 0.19.1 and the Unified v21 settings. We used the existing two-position scores from Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b) at 1 µM, with equal weight for gene increases and decreases. See the [input check](SECOND_GENE.md). These nominal inputs tell us nothing about dose in patients. The score could reflect an adaptive response, drug recognition or noise. Previous knowledge in a pretrained model cannot be excluded.
2. **Learn the relationship to patient results.** Use [ParticleGAN 0.19.1](https://pypi.org/project/particlegan/0.19.1/) with the [Alzheimer’s Unified v17 settings](../formulation.active.json) for each new fit. Learn a joint distribution of the clinical measurement, the molecular score and the outcome, with one total vote per drug. For comparison remove the molecular coordinate. Fit preprocessing inside each training group. Center scores using the mean across training drugs. Include each training example and its sign reversal with equal weights. The held family’s outcome never enters the fit. The model sees no names or family labels in this step.
3. **Make a forecast.** Draw 4,096 examples per run and average the nearby outcomes at the observed inputs. Reverse the inputs and subtract that forecast from the original, then divide by two. Average the two seeds. Generated examples do not increase the number of drugs or trial participants. Repeat with a line fitted to the generated examples. Also fit simple rules directly on the observed training data. Rotation assigns the next training drug’s score in sorted order while leaving held inputs unchanged.
4. **Check the claim.** Average absolute error across comparisons within drug, then equally across drugs. Require at least 10% lower average error than each required control, better results with each seed, better results after dropping any one family from scoring and a negative upper limit for the difference over 10,000 resamples of whole families. This last range describes variability in this sample. See [every contrast](molecule_forecast/comparisons.csv) and [the final decision](molecule_forecast/evaluation.json).

[Training groups](molecule_forecast/training.csv) · [72 runs](molecule_forecast/runs.csv) · [All predictions by seed](molecule_forecast/individual.csv) · [Learning curves and bias](molecule_forecast/scores.csv) · [Drug errors](molecule_forecast/by_drug.csv) · [Gaps](molecule_forecast/gaps.csv) · [Remove a family](molecule_forecast/removals.csv) · [Coverage](molecule_forecast/support.csv) · [Spread and correlations](molecule_forecast/covariance.csv)

## Replay

Start in this directory using Python 3.11, the same dependencies and the verified wheel from the [release instructions](RELEASE.md). Set WHEEL to the published wheel path. The default prediction command replays the saved states without training. Run the final two commands only for a new fit, setting MODELS to an empty directory outside this checkout.

```sh
export PYTHONPATH=..:../trial_effects PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B molecule_data.py --check
python -B molecule_predict.py --wheel "$WHEEL"
python -B molecule_eval.py --check
python -B -m unittest test_molecule_forecast

python -B molecule_fit.py --wheel "$WHEEL" --root "$MODELS" --fit $(seq 0 71)
python -B molecule_predict.py --wheel "$WHEEL" --root "$MODELS"
```
