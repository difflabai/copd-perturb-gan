# Can a first hallway walk rule out low oxygen saturation on the second?

Of 37 people with COPD whose oxygen saturation was above 88% after their first hallway walk, eight finished the second at or below 88%. All 61 had resting saturation above 88% before their first walk. Resting saturation alone would have missed all 31 low second-walk readings.

## What the treatment evidence shows

The Liu cohort comprised 61 people with moderate to very severe COPD referred for pulmonary rehabilitation. Chronic oxygen users and people using walking aids were excluded. The analysis uses the two hallway six-minute walks recorded during the pre-rehabilitation assessment. The workbook supplies post-walk snapshots. It cannot recover the continuous oxygen nadir or establish a benefit from prescribing oxygen. Individual smoking exposure and cessation were unavailable for subgroup analysis. [Original study and measurements](https://doi.org/10.1371/journal.pone.0162444)

Of 24 participants at or below 88% after their first hallway walk, 23 repeated the finding. Of the 37 above it, eight crossed the threshold on the second walk. At cutoffs of 86% and 90%, a first hallway reading missed 5/23 and 4/35 low second readings, respectively. The same people also walked on the GRAIL treadmill. At 88%, a first treadmill reading missed 4/9 low second treadmill readings. Staff recorded the treadmill reading after stepping down, and 77% completed the second treadmill test during pre-rehabilitation. The two settings therefore cannot be pooled as independent observations. In a separate continuously monitored series of 88 people with COPD, 51 reached 88% or lower on at least one of three walks and 26 did so on all three. [Alternative thresholds and test settings](clinical_screens.csv) · [Liu protocol](https://doi.org/10.1371/journal.pone.0162444) · [Chatterjee retest study](https://pubmed.ncbi.nlm.nih.gov/19468196/)

Oxygen benefit requires an assessment of symptoms, activity and equipment burden. In Eaton’s blinded crossover trial of 41 people with exertional desaturation, 28 responded to oxygen acutely on walking distance or breathlessness, 23 had a short-term quality-of-life response, and 17 met both definitions. Selecting on acute response alone would have missed 6/23 quality-of-life responders and included 11/28 people without that response. Fourteen of the 34 who met either definition declined continued oxygen, 11 citing acceptability or tolerability. The hallway model has no oxygen-versus-air outcomes on which to select treatment. [Randomized oxygen-versus-air trial](https://publications.ersnet.org/content/erj/20/2/306.full)

## Screening results in held-out participants

A person-level split yielded 31 development participants with both predictors and a recorded endpoint. We reserved 30 people for evaluation. Of these, 30 had both predictors, and 30 had both predictors and a measured outcome for probability scoring. We froze all predictions before the scoring step. Missing predictors trigger assessment. A predicted risk below 10% would omit a visit. With the direct rule, a negative early screen would omit it. [Frozen design](PROTOCOL.md) · [Forecast hashes at 882d308](https://github.com/difflabai/copd-perturb-gan/blob/882d308/research/followup_screen/forecast_hashes.csv)

| Held-out rule | Proposed skips | Later events missed | Unknown outcomes among skips | Sensitivity lower limit | Negative predictive value lower limit | Brier loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early threshold | 17 | 4 | 0 | 53.9% | 53.9% | 0.133 |
| Development event rate | 0 | 0 | 0 | 83.8% | — | 0.258 |
| Event rate by early screen | 0 | 0 | 0 | 83.8% | — | 0.109 |
| Penalized logistic regression | 2 | 1 | 0 | 75.0% | 2.5% | 0.095 |
| Observed-data kernel | 3 | 1 | 0 | 75.0% | 13.5% | 0.097 |
| ParticleGAN primary | 2 | 1 | 0 | 75.0% | 2.5% | 0.100 |
| ParticleGAN challenger | 2 | 1 | 0 | 75.0% | 2.5% | 0.100 |

The columns show **one-sided 95% lower confidence limits**. Sensitivity counts the share of later events flagged. Negative predictive value counts the share of skipped assessments without a later event. We treated every missing skipped outcome as an event and every missing flagged outcome as a nonevent for these limits. A dash means no assessments were skipped. The research criterion required both limits to reach 90%. Even a perfect record needs at least 29 independent observations in each denominator to pass. No rule qualified. [Observed and conservative counts](policies.csv) · [Early and later outcomes](transitions.csv)

Lower Brier loss indicates more accurate probabilities. Here logistic regression scored 0.095 and ParticleGAN scored 0.100. The paired difference (ParticleGAN minus logistic) was +0.004, with a participant-bootstrap 95% interval of -0.002 to +0.010. Both ParticleGAN settings produced identical risks on these participants. The bootstrap holds the fitted rules fixed. The split is internal to a previously studied public cohort. A policy that actually withheld assessment would need a prospective comparison measuring patient outcomes and burdens. [Probability scores](scores.csv) · [Frozen study decisions](decision.json)

## Reproduce from the repository root

```sh
python -m pip install -r research/functional_followup/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/followup_screen/project.py inputs
python -B research/followup_screen/train.py freeze
python -B research/followup_screen/project.py outcomes
python -B research/followup_screen/evaluate.py
python -B research/followup_screen/clinical.py
python -B research/verify_formulation.py --check-pypi
```

The input step verifies the public file by SHA-256 and masks the evaluation outcomes. The freeze step replays four saved fits and the five reference rules. To refit, run `python -B research/followup_screen/train.py fit SETTING SEED` after preparing inputs for each of `primary` and `challenger` with seeds 22 and 251, then freeze and evaluate. Each fit uses 3,000 updates under the shared ALZ Unified v17 formulation on ParticleGAN 0.16.2. The saved receipts include training participant counts, learning-curve measurements, optimizer rates and forecast digests. [Formulation](../patient_outcomes/formulation.json) · [Fit receipts and weights](fits/fold-1)
