# How often does a 30-metre walking gain accompany better health status in COPD?

In a 90-day randomized COPD trial, **17/25** people assigned extra breathing training improved both walking distance by at least 30 m and COPD Assessment Test score by at least two points, compared with **4/26** controls. In a separate Dutch cohort, 25/61 gained at least 30 m on a second test before rehabilitation started.

Pair a consistently administered walking test with a patient-reported health measure. The randomized contrast supports a short-term benefit from the more time-intensive program. The current forecast cannot substitute for either assessment.

## What the randomized training comparison showed

In Xiamen, both arms had a daily 30-minute session of whole-body breathing exercise. The added active cycle of breathing group had a further 30-minute session daily. The 51 completers had paired walking and CAT scores. Four of 29 assigned added training and three of 29 controls withdrew after one month. At least 30 m of walking gain occurred in 24/25 assigned the combined program and 16/26 assigned whole-body exercise alone. Among completers, the between-arm difference in the proportion reaching 30 m was +34.5 percentage points (95% CI +12.1 to +53.7). Of those who gained 30 m, 17/24 and 4/16 respectively also reached the CAT improvement threshold. Among those who fell short on distance, 0/1 and 3/10 still reached it on CAT. Over all 58 randomized people the observed counts bound the 30-metre response difference between +17.2 and +41.4 percentage points. The joint walking and CAT response difference lies between +34.5 and +58.6 points. These bounds reflect missing outcomes alone. The extra time spent exercising limits attribution to one breathing technique. The available data lack arm-specific harms and individual smoking exposure or cessation. [Lai et al. and workbook](https://doi.org/10.1371/journal.pone.0349597) · [CAT reference estimate](https://pubmed.ncbi.nlm.nih.gov/24621681/) · [Linked outcomes](collateral.csv)

## What happened before treatment in a different setting

In a Dutch cohort, 61 people with COPD took two six-minute tests in a 125-metre circular hallway during pre-rehabilitation assessment. The second distance averaged **24.8 m farther** (published 95% CI 15.2 to 34.4). Twenty-five of 61 crossed 30 m (41.0%, Wilson 95% CI 29.5% to 53.5%) and 11/61 crossed 50 m. Participants using walking aids or chronic oxygen were excluded. The healthy volunteers had only one overground test and are excluded. The Xiamen trial used a flat 30-metre corridor and repeated testing at assessment. The Dutch figures describe between-test variability and practice in that setting. Subtracting them from the randomized result would mix protocols, populations and follow-up times. [Liu et al. and workbook](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0162444) · [Counts across thresholds](arms.csv)

The original model assigned essentially zero probability to a walking shortfall in Xiamen, where 11/51 fell short. Applying the same source fits to the pretreatment retest gave an average anchored forecast of 9.5%, while 36/61 (59.0%) fell short. The Chinese trial measures response over a treatment period. The Dutch retest measures performance on a second walk before treatment. Neither establishes lung repair or long-term daily activity.

## Could the model identify who would fall short?

The observed adverse outcome rate was 21.6% among 51 measured trial participants. Brier score is the average squared error of the probability forecast, where lower is better. A model predicting the same risk for everyone has AUROC 0.5. [All scores](scores.csv) · [Paired uncertainty versus each comparator](comparisons.csv)

| Forecast | Average predicted risk | Brier score | AUROC |
| --- | ---: | ---: | ---: |
| ParticleGAN, direct | 0.0% | 0.2157 | 0.500 |
| ParticleGAN, anchored | 9.1% | 0.1848 | 0.439 |
| ParticleGAN challenger, direct | 0.0% | 0.2157 | 0.500 |
| ParticleGAN challenger, anchored | 9.1% | 0.1848 | 0.439 |
| Source logistic regression | 22.8% | 0.1692 | 0.561 |
| Observed source events, weighted | 19.2% | 0.1708 | 0.484 |
| Observed source changes, weighted | 19.2% | 0.1708 | 0.484 |
| Source prevalence | 21.9% | 0.1692 | 0.500 |

Neither primary readout passed the rule requiring lower Brier error than every simple comparator with the paired intervals excluding zero. Both ParticleGAN settings yielded the same recorded probabilities here. Training used measured pairs in a separate cohort. We reused the four published forward checkpoints, two settings and two seeds, on ParticleGAN 0.16.2 with the byte-identical Alzheimer’s Unified v17 formulation. The anchored readout transfers generated within-person changes to a participant’s actual starting score. These are model draws from the training data distribution. The patient counts above come from the trials. [Original fits and source studies](../functional_transport/README.md) · [Frozen probabilities](https://github.com/difflabai/copd-perturb-gan/commit/d75145fa998a11bf953a910df35f3b205d168131) · [Protocol](PROTOCOL.md)

## Reproduce

From a Python 3.11 environment, install the pinned study dependencies with `python -m pip install -r research/meaningful_change/requirements.txt`. Run `python -B research/replay_treatment.py` for the complete audit. To reproduce this analysis alone with the checked-in development pairs and target inputs, run the following commands. The score step retrieves and checks the public clinical data by SHA-256.

```sh
python -B research/meaningful_change/retest.py inputs
python -B research/meaningful_change/forecast.py
python -B research/meaningful_change/retest.py outcomes
python -B research/meaningful_change/score.py
```
