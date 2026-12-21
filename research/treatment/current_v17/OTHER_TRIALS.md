# Can we tell how much easier breathing will feel?

**We picked up the benefit of umeclidinium twice, but underestimated it both times.** In one study we expected people to gain 0.71 points on a questionnaire about living with COPD. The gain when umeclidinium was added to two inhaled medicines averaged 1.80 points. In a second study, against salmeterol, we expected 0.53 and saw 1.94.

**What this changes.** Airflow can help us decide what to investigate. It cannot replace asking people how they feel. In three comparisons between different drugs we got one direction right, missed one and predicted a tie once. None of this identifies a new treatment.

![We predicted smaller gains than the trials reported in two comparisons involving umeclidinium. We missed the direction of the difference between formoterol and arformoterol.](../../../docs/other-trials.svg)

## Ten more trials

We found a matching airflow measure in **10 of 22** further trials. A positive difference favors the first treatment. Airflow is the volume blown out in the first second, measured before the next dose or bronchodilator. Daily health is the difference on the St George’s Respiratory Questionnaire, with the sign reversed. The numbers compare groups. They do not tell us how many individuals felt a meaningful change.

| Trial comparison | Weeks | Airflow, mL | Our forecast | Reported daily health |
| --- | ---: | ---: | ---: | ---: |
| [Add umeclidinium](https://clinicaltrials.gov/study/NCT02164513?tab=results) | 52 | +97 | +0.71 | +1.80 |
| [Umeclidinium vs salmeterol](https://clinicaltrials.gov/study/NCT03034915?tab=results) | 24 | +75 | +0.53 | +1.94 |
| [Formoterol vs arformoterol](https://clinicaltrials.gov/study/NCT00250679?tab=results) | 26 | −11 | −0.07 | +3.03 |
| [Glycopyrronium vs tiotropium](https://clinicaltrials.gov/study/NCT01613326?tab=results) | 12 | 0 | 0 | −0.65 |
| [Add indacaterol](https://clinicaltrials.gov/study/NCT01120691?tab=results) | 64 | +70 | +0.49 | +2.07 |
| [Add glycopyrronium](https://clinicaltrials.gov/study/NCT01917331?tab=results) | 52 | +63 | +0.43 | +1.69 |
| [Glycopyrronium twice vs once daily](https://clinicaltrials.gov/study/NCT02371629?tab=results) | 26 | +48 | +0.32 | +1.94 |
| [Add budesonide and change inhaler](https://clinicaltrials.gov/study/NCT02157935?tab=results) | 26 | +33 | +0.22 | +1.30 |
| [Lebrikizumab vs placebo, high biomarker group](https://clinicaltrials.gov/study/NCT02546700?tab=results) | 24 | +29.3 | +0.19 | −0.80 |
| [Itepekimab vs placebo, former smokers](https://clinicaltrials.gov/study/NCT04751487?tab=results) | 52 | +25 | +0.17 | +0.67 |

The model got seven directions right, including all three add-ons. Giving the win to the treatment with higher airflow makes exactly the same calls. The glycopyrronium comparison against tiotropium had identical rounded volumes. The formoterol comparison had only 97 and 94 questionnaire results at 26 weeks and no matching test of the difference. A miss against an uncertain point estimate does not establish which drug was better.

* [IMPACT](https://pmc.ncbi.nlm.nih.gov/articles/PMC7444357/) compared adding umeclidinium with staying on fluticasone furoate and vilanterol. The 95% interval for daily health was +1.1 to +2.4. On-treatment serious events affected 895/4,151 vs 850/4,134.
* [EMAX](https://pmc.ncbi.nlm.nih.gov/articles/PMC6821007/) compared single agents. Its 95% interval was +0.61 to +3.27 in a secondary comparison. Serious events affected 35/804 vs 38/809, with four vs zero reported deaths. The counts alone do not establish cause. Treatment backgrounds, prior flare-ups and smoking histories differ between trials.

[Original tests and visit counts](comparators/results.csv) · [Smoking and severity](comparators/population.csv) · [Harms and follow-up](comparators/harms.csv)

## One training study mattered more than the model

In [the first test](LINKED.md), one study with just eight and five end measurements had a 570 mL difference. Much of that gap was already present before treatment. We kept it in the main test and also trained again without it. **The average miss fell from 1.32 to 1.02 points.** No test trial changed.

Our main prediction averaged similar examples from ParticleGAN. Another way to use the same examples was more accurate. We fitted one straight line to all of them. A 100 mL advantage translated to a predicted gain of 1.44 points with the small study included, and 2.77 without it. For comparison, a line through the original studies gave 1.19 and 2.82.

| Average miss in daily health points | All training trials | Without that one study |
| --- | ---: | ---: |
| Main ParticleGAN forecast | 1.316 | 1.016 |
| Line through real measurements | 1.146 | 0.841 |
| Line through ParticleGAN examples | **1.057** | **0.833** |

In a [closer look after grading](other_trials/slopes.csv), the line through generated examples beat the real-data line by 0.088 points (95% interval 0.021 to 0.154). It stayed ahead whichever one of the nine treatment groups we left out of scoring. After dropping the small training study the lead shrank to **0.008** (−0.007 to +0.023). This is worth checking on new studies. It falls short of a dependable improvement.

## Did ParticleGAN add value?

We held out the other trials and excluded the test drugs from the [first training set](LINKED.md). That left **18 trials of 12 medicines**. We counted both directions of each comparison so reversing the order should reverse the prediction. This adds no patients. Every training medicine had equal weight. We measured the absolute miss in SGRQ points, averaging within treatment groups before averaging across them. The test has **10 trials in 9 groups**.

| Approach | Average miss, lower is better |
| --- | ---: |
| Predict a tie | 1.563 |
| Average similar real comparisons | 1.301 |
| Straight line through real measurements | 1.146 |
| ParticleGAN v17 before smoothing | 1.553 |
| **ParticleGAN v17 with smoothing, main test** | **1.316** |
| v21 with smoothing | 1.307 |
| Straight line through smoothed v17 examples | 1.057 |
| Smoothed v17 with the measurements unpaired | 1.522 |

Averaging similar generated examples did worse than fitting the line to those same examples by 0.259 points (95% interval 0.061 to 0.453). Its two runs missed by 1.313 and 1.320. Earlier checkpoints missed by 1.312 and 1.317. Forecasts had only one fifth of the observed spread.

The [plan](OTHER_TRIALS_PLAN.md) required at least 10% lower error than every comparison rule, a paired interval below zero against the strongest rule, both runs ahead and a loss of accuracy when the two measurements were unpaired. **The main forecast did not pass.** The intervals come from 10,000 resamples of treatment groups with forecasts fixed. They omit variation from retraining and uncertainty within each study. We compared the [two straight lines](other_trials/slopes.csv) in more detail after scoring. These are small retrospective checks on public studies we already knew. We used group measurements only. Our CellGemma results play no part in this test.

[Selection rules](OTHER_TRIALS_REVIEW.md) · [All inclusions and exclusions](other_trials/review.csv) · [Training drugs](other_trials/training.csv) · [Trial data](other_trials/pairs.csv) · [Predictions](other_trials/predictions.csv) · [Learning curves](other_trials/runs.csv) · [Errors](other_trials/errors.csv) · [Leaving each group out](other_trials/leave_one_out.csv)

## Reproduce this test

[Plan](https://github.com/difflabai/copd-perturb-gan/commit/24fa03d0b6c9ded553f44a120967c1f9d1586fa2) · [Inputs](https://github.com/difflabai/copd-perturb-gan/commit/a5330100fcf2fa96ffcf841e71194654279b80bb) · [Forecasts before grading](https://github.com/difflabai/copd-perturb-gan/commit/ec4ad5e0a1a39c6c811b75025012a4f6ade1910f)

Use the [0.19.1 environment](RELEASE.md) and [Alzheimer’s settings](../formulation.active.json) in this directory. The main model uses unified_v17, adding independent variation of 0.10 training standard deviations on each axis. Each run uses 3,000 steps, with checks at 750, 1,500 and 3,000. Each checkpoint has 4,096 generated examples. The main forecast averages nearby examples using a width of half a training standard deviation, takes half the difference between forward and reverse directions and averages the two seeds. These commands check the saved results and independently repeat all 16 fits with the verified wheel in `W`.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B other_trials_fit.py --check
python -B other_trials_eval.py --check
python -B other_trials_lines.py --check
python -B -m unittest test_other_trials
cache=$(mktemp -d)
python -B other_trials_fit.py "$cache" --wheel "$W" --index $(seq 0 15)
python -B other_trials_fit.py "$cache" --check
```

For the source extraction, point `DATA` at the cache with the [original study records](comparators/reports.csv) in `outcomes/TRIAL.json` using each trial identifier. Run `python -B other_trials_data.py "$DATA" --check`.
