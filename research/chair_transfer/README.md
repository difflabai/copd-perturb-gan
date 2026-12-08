# How much can the chair change a COPD rehabilitation result?

Thirteen of 49 patients crossed a three-repetition improvement threshold on only one of two one-minute chair-rise tests. Both changes were measured against the same practice session. Eight crossed the threshold only on the 46 cm chair and five only on the individually adjusted chair. Even among the 11 tested at the same recorded height on both days, three changed classification. Recording chair height, using the same setup at follow-up and repeating a borderline result would make an individual change easier to interpret. [Paired classifications](classification.csv) · [Randomized crossover study](https://doi.org/10.1183/23120541.00033-2022)

![Left, patient changes on the two chairs compared with practice. Point area shows how many patients had a pair of scores. Right, frozen predictions and measured within-person differences in the 23 held patients.](chairs.png)

## What happened to each person?

All 49 Swiss inpatients first practised on a chair fitted for 90° knee flexion. They then used that setup and a 46 cm chair on successive days in randomized order. Participants could rise without using their hands. Mean FEV₁ was 43% predicted. Forty-seven had positive smoking exposure, with a median of 52.5 pack-years across all 49. The release omits current smoking status. Among those 47, 12 crossed the threshold on only one follow-up. Three repetitions is the estimated minimal important difference from separate rehabilitation cohorts. The short crossover did not measure sustained gains from treatment. [Trial and participant eligibility](https://doi.org/10.1183/23120541.00033-2022) · [Dryad records and data dictionary](https://doi.org/10.5061/dryad.z8w9ghxfq) · [Threshold validation](https://doi.org/10.1183/13993003.01871-2016)

| Gain from the practice session at the three-rise threshold | Adjusted chair below threshold | Adjusted chair reached threshold |
| --- | ---: | ---: |
| 46 cm chair below threshold | 19 | 5 |
| 46 cm chair reached threshold | 8 | 17 |

Four patients did at least three more rises on the adjusted chair than on the 46 cm chair. Ten did at least three fewer. The mean difference accounting for test order was −0.79 rises (95% interval −1.42 to −0.18). End leg effort was 0.55 Borg points higher (+0.19 to +0.96) and breathlessness 0.23 higher (−0.10 to +0.55) on the adjusted setup. The threshold classification changed in four of 24 tested on the standard chair first and nine of 25 tested on the adjusted chair first. The measurements capture chair effects, practice and day-to-day variation. The records cannot assign every discrepancy to changing the height. [Outcomes by adjustment and sequence](trial.csv) · [Period-adjusted differences](sequence.csv)

## Could the model select a better setup?

We trained on 26 people and froze forecasts before scoring the remaining 23, holding out whole people within adjustment stratum and sequence. The inputs were height adjustment, practice repetitions and practice breathlessness. Each held person actually performed both tests, allowing direct evaluation of the chosen result. ParticleGAN and real-only ridge regression picked the same chair for all 23 and selected the adjusted chair once. That person did the same number of rises and reported the same end breathlessness and leg effort on both visits. Three other held people did at least three more rises on the adjusted chair. The model missed all three. [Protocol](PROTOCOL.md) · [Frozen patient predictions](https://github.com/difflabai/copd-perturb-gan/commit/3507944d1cfb0cb374e3d1cf35bfd48c70cbe6db)

The mean performance under the model's choices was 15.74 rises, the same as using the 46 cm chair for everyone. Choosing the physically higher of the two setups gave 15.87. Mean absolute error in predicting each person's difference was 2.06 rises for the final model and 2.05 for real-only ridge. ParticleGAN missed the one-rise advantage required for advancement. The data cover patients able to rise unaided in one clinic. The consequences of adjusting household seating for people who need help to stand remain untested. [Chair choices and paired contrasts](choices.csv) · [All checkpoints and fresh draws](errors.csv)

## What else changes the interpretation?

The recorded standard height was 46 cm in all 49. Two adjusted visits differed from the stated target, by 0.1 and 1.0 cm. The conclusion persisted after excluding those two records. One participant had different oxygen flow across visits. Nine people had an oxygen nadir of 88% or below on only one randomized test. In an exploratory timing check, the end reading missed 11 of 41 low nadirs in eight people. We excluded one implausible end value of 2% from that check (recorded nadir 91%, one-minute recovery 93%). These are oximetry observations during an exercise test. [Setup checks](checks.csv) · [Oximetry timing](oxygen_timing.csv)

In the separate HOMEX-1 randomized trial, supported home strength training after pulmonary rehabilitation yielded **2.6 additional one-minute chair rises** versus usual care at 12 months (95% CI +0.22 to +5.03). The primary breathlessness result was uncertain (+0.28 CRQ points, −0.23 to +0.80). Of 123 randomized patients, 104 completed follow-up. Investigators attributed no hospitalization or serious adverse event to training. In a different 278-person trial, a rehabilitation app had no clear 12-week advantage over a booklet, exercise encouragement, and telephone contact for either chair rises or COPD health status. For a patient seeking easier transfers, the supported strength program has randomized evidence on that task. Breathlessness and daily activity warrant their own measurements. [HOMEX-1](https://pubmed.ncbi.nlm.nih.gov/35952766/) · [App trial](https://doi.org/10.1136/thorax-2024-221803)

## Reproduce

Install [requirements.txt](requirements.txt) in Python 3.11. From the repository root the following commands verify the public archive hashes, refit both seeds and both settings using the latest checked ParticleGAN 0.16.2 and the unchanged ALZ Unified v17 formulation, restore the generators, and check the saved results. Analysis intervals resample people within randomization stratum and order, with the fitted rule held fixed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
study=research/chair_transfer
cache=/tmp/copd-chair-tests
python -B "$study/fit.py" "$cache" --jobs 4
python -B "$study/predict.py" "$cache"
python -B "$study/evaluate.py" "$cache"
python -B "$study/monitor.py" "$cache"
python -B "$study/plot.py" "$cache" "$cache/chairs.png"
cmp "$cache/chairs.png" "$study/chairs.png"
```
