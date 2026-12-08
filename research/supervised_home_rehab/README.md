# Does baseline function help choose between two home rehabilitation programs for COPD?

**ParticleGAN, ridge regression and the development-group averages all chose group 1 for every one of 30 reserved patients.** Fourteen of the 15 assigned to group 1 finished a set of everyday tasks faster after six weeks. All 15 assigned to group 2 took longer. Personalizing the offer added zero over giving everyone group 1. The protocol and data file use different descriptions of the treatment codes, so this result cannot establish whether live supervision or independent practice produced the larger gain. [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/43408dd94fdd327df00ebad058e11091bd525d26) · [Author’s dataset](https://doi.org/10.17632/xxfn9py9s8.1) · [Study protocol](https://doi.org/10.7860/JCDR/2026/87431.24038)

![Held patients’ daily-task gains at six weeks and favorable, other and missing patient ratings in the separate iTrain study.](home_rehabilitation.png)

## What changed in the randomized home programs?

The six-week study compared real-time video supervision with the same exercises performed independently at home. The protocol included a booklet, exercise log and reminder calls, with sessions of about 55 minutes six days per week. Its Londrina test times five activities, including carrying bags, hanging clothes and reaching shelves. A shorter time is better. Each patient contributed one observed program outcome. The public file contains no measure of actual session attendance, adverse events, smoking history, time spent active at home or outcomes beyond six weeks. [Interventions and assessments](https://doi.org/10.7860/JCDR/2026/87431.24038)

| Six-week outcome | Group 1 | Group 2 |
| --- | ---: | ---: |
| Held patients completing the daily tasks faster | 14/15 | 0/15 |
| Mean time saved on the held test, in recorded units | +1.78 | −2.20 |
| All patients completing the daily tasks faster | 28/30 | 0/30 |
| Mean time saved across all patients | +1.86 | −2.42 |
| All patients gaining Berg balance points | 27/30 | 6/30 |
| Mean change in Berg balance points | +9.17 | −4.60 |

The unadjusted time-gain difference between groups in the reserved patients was 3.98 recorded units (95% Welch interval 2.88 to 5.08). Across all 60 it was 4.28 (3.54 to 5.02). The file omits the time unit. Sixteen entries at each visit have hundredths above 59, which rules out interpreting the whole column as minutes and seconds separated by a decimal point. In an exploratory calculation using the two 30-person gain distributions exactly as observed, zero to one of 30 hypothetical pairs could favor group 2, depending on the pairing. No participant received both programs, and these finite-sample bounds omit population uncertainty. [All measured outcomes](outcomes.csv) · [Arm differences](randomized.csv) · [Bounds from the two gain distributions](possible_benefit.csv)

**The treatment name changes with the coding assumption.** The protocol text and flowchart both call group 1 video-supervised and group 2 independent. The SPSS file labels group 1 “control” and group 2 “experimental” and gives no program name or delivery records. Reading the numeric codes as the protocol group numbers favors video supervision. Reading the experimental arm as the program with added supervision favors independent practice. The outcome direction cannot verify which coding was used. An arm key linked to actual session delivery would resolve this. [Protocol flowchart](https://www.jcdr.net/articles/images/24038/24038_1.jpg) · [SPSS file and deposit description](https://data.mendeley.com/datasets/xxfn9py9s8/1)

The protocol required age 45–85, FEV₁ above 50% predicted, FEV₁/FVC below 0.70 and a MoCA score above 24. All 60 are in the age range, while 18 have baseline cognitive scores of 24. Eight baseline FEV₁ values are 50 or lower. Interpreting the stored ratio as a percentage gives 57 at or above 70, including 14 above 100. No record passes all the literal cutoffs together under this interpretation. The stored ratio is within one point of 100 times the two listed values divided in 49/60 baseline and 57/60 follow-up records. A quotient of two percent-predicted values cannot establish the actual FEV₁/FVC. The file omits the spirometry units and the measurements used to establish eligibility. The applicability of this sample to the intended COPD population remains unresolved. [Source checks](source_checks.csv)

## Did the forecasts improve the treatment choice?

We fitted a separate distribution for each arm using 15 development patients and evaluated choices in the other 15 from each arm. Each forecast used only the participant’s baseline task time and balance score. The two seed forecasts were averaged after 3,000 updates. Development outcomes informed fitting. The reserved follow-ups stayed unopened until the 30 choices and all eight model archives had been pushed. [Plan](PROTOCOL.md) · [Frozen model outputs](forecasts.csv)

| Rule | Held offers to group 1 | Mean absolute error for the program received |
| --- | ---: | ---: |
| Development-group averages | 30/30 | 1.11 |
| Separate ridge regressions | 30/30 | 1.16 |
| ParticleGAN, prespecified final checkpoint | 30/30 | 1.34 |

The final model predicted a group 1 advantage of 2.16 to 7.70 units across the 30 baseline profiles. The 750-update checkpoint had lower assigned-arm error (1.04) and made the same 30 choices. Using the actual randomized assignments and development-only regression adjustment, the final rule gained 3.89 units over always offering group 2 (multiplicity-adjusted interval 2.71 to 5.28). Its difference from always offering group 1 and from ridge was exactly zero because the offers were identical. The criterion for validating personalized offers failed. Fifteen held patients received the arm the rule chose. The study cannot observe the other treatment outcome for any individual. [Policy values](policy_values.csv) · [Paired policy comparisons](contrasts.csv)

## What do clearly labeled programs tell us?

The independent iTrain trial randomized 120 people with COPD, 40 per arm, to two years of supervised home telerehabilitation, unsupervised treadmill training or usual care. Both exercise arms had a supervised introductory treadmill session. The telerehabilitation package also included monitoring and self-management support, so the trial cannot isolate the effect of supervision alone. Each group included 39 current or former smokers and 28 people with FEV₁ below 50% predicted. At six months, **17/32 rated patients in supervised training reported favorable overall change, compared with 8/33 in independent training and 4/30 in usual care**. The direct supervised-minus-independent difference among respondents was 28.9 percentage points (approximate 95% interval 5.2 to 48.5). Even if all seven missing independent-training ratings were favorable and all eight missing supervised ratings were unfavorable, the observed trial groups would differ by 2/40, or 5 points. Reversing those assumptions gives 42.5 points. These are missing-data bounds for this sample on a secondary, patient-reported outcome. [iTrain, Tables 1 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10111997/) · [Direct comparison](itrain_contrast.csv)

Over two years the combined hospital and emergency-visit rates were 1.18, 1.14 and 1.88 per person-year for supervised training, independent training and usual care respectively. Both active programs had fewer events than usual care. Their similar observed rates leave the extra effect of supervision on hospital use uncertain. There were 3, 4 and 2 deaths among the 40 randomized to each arm. The authors reported no treadmill-related injuries. Equipment and other medical problems sometimes interfered with exercise. This trial supports testing live support for how patients feel while preserving access to independent training. A named program comparison with verified delivery, baseline functional measurements, patient-reported change and hospital outcomes would test whom the extra support helps. [iTrain, Tables 2–4 and safety results](https://pmc.ncbi.nlm.nih.gov/articles/PMC10111997/) · [Extracted counts](itrain.csv)

## Reproduce

Install the [requirements](requirements.txt). From this directory run the following commands. The source reader verifies the authors’ SPSS checksum. The fitter checks the current PyPI version, installed package sources against the wheel and the exact ALZ Unified v17 specification.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache_dir=/tmp/copd-supervised-home
python -B fit_home.py "$cache_dir" --jobs 4
python -B forecast.py "$cache_dir"
python -B forecast.py "$cache_dir" --replay
python -B evaluate.py "$cache_dir"
python -B independent.py "$cache_dir"
python -B figure.py "$cache_dir"
```

All eight fits used ParticleGAN 0.16.2. Refitting from a second download reproduced every stored array in all eight archives. At a matched arm and seed, both reference settings produced identical arrays. The saved final generators reproduced the original draws. Fresh noise changed the mean absolute gain forecast by 0.020 units in group 1 and 0.030 in group 2. All 30 final offers stayed the same. [Settings](../replication_priorities/inputs/formulation.json) · [Restored and fresh forecasts](fresh.csv)
