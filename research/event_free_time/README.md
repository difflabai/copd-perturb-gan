# How much time does azithromycin add before a first COPD exacerbation?

Among participants at elevated risk of an exacerbation, 250 mg of azithromycin daily alongside usual care yielded **31.6 additional days before a first treated COPD exacerbation** over 360 days compared with placebo. The published medians differed by 92 days. The 31.6-day estimate averages the time without a first attack across participants over the fixed window.

MACRO randomized 1,142 people with at least 10 pack-years of smoking and airflow obstruction. Of those randomized, 558 azithromycin and 559 placebo participants returned for follow-up. The respective first-event counts were 317 and 380. The trial reported median times of 266 and 174 days (hazard ratio 0.73, 95% CI 0.63–0.84). Linear interpolation on the transcribed grid gives approximately 269 and 176 days. Current smokers comprised 21% and 23% of the original arms. The estimates pool smoking histories. [MACRO trial and Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3220999/)

Patients with hearing impairment, resting tachycardia or apparent QT-prolongation risk were excluded. Among those assessed, 27% versus 21% had an audiogram-confirmed decrease in hearing. Among tested participants newly colonized with selected organisms, 81% versus 41% had macrolide resistance. These outcomes matter when weighing a first-exacerbation delay. The curve measures neither structural lung repair nor time gained in everyday activity. [MACRO trial safety results](https://pmc.ncbi.nlm.nih.gov/articles/PMC3220999/)

## When the benefit accrued

| Follow-up window | Azithromycin, days | Placebo, days | Difference, days |
| --- | ---: | ---: | ---: |
| First 180 days | 135.1 | 123.1 | 12.0 |
| Second 180 days | 90.0 | 70.4 | 19.6 |
| Full 360 days | 225.1 | 193.5 | 31.6 |

These values integrate event-free survival from the original treatment assignments. The second-half values include everyone in the original risk sets. Monotone bounds from the 65 transcribed landmarks put the full-window difference at 28.0 to 35.2 days. Reading 257 landmarks gives 31.64 days. These checks measure integration resolution. Individual event and censoring times would be needed to estimate sampling uncertainty directly. [Areas and bounds](areas.csv) · [Figure calibration](design.json)

## Can halfway results predict the later benefit?

The observed second-half difference was 19.6 days. The best simple forecasts on the arm curves and on the days gained were **most recent four intervals** and **all eight early intervals**, respectively. Neither ParticleGAN variant met the rule for advancement to validation in an independent trial.

| Forecast at the midpoint | Mean arm error, percentage points | Expected later gain, days | Error in gain, days |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 2.70 | 16.94 | 2.66 |
| ParticleGAN challenger | 2.65 | 16.92 | 2.68 |
| All eight early intervals | 3.41 | 20.42 | 0.82 |
| Most recent four intervals | 0.90 | 20.66 | 1.06 |
| No later events | 10.46 | 18.76 | 0.84 |
| Weibull | 1.63 | 25.32 | 5.72 |

The eight early intervals per arm are repeated observations in a single trial. The four fits had average training errors of 0.0208, 0.0208 and 0.0209 cumulative-hazard units at 300, 1,000 and 3,000 updates. Two seeds check model variation. Neither seeds nor interval counts quantify patient uncertainty. The authors had published the figures before this retrospective analysis. [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/a69b30a) · [Model results](metrics.csv) · [Study protocol](PROTOCOL.md)

## Reproduce the analysis

Use the [original trial Figure 2](https://ai2-s2-public.s3.amazonaws.com/figures/2017-08-08/014c521f3d65ca5a55f5cde2540a8e8b1fbd9ecb/6-Figure2-1.png) as `figure.png`. The analysis stops at the day-360 tick. Use the pinned patient-outcomes environment. The shared training code uses **ParticleGAN 0.16.2**, the exact ALZ `unified_v17` configuration, both seeds and both transport settings. [Formulation](../patient_outcomes/formulation.json) · [Requirements](../patient_outcomes/requirements.txt)

From the repository root, regenerate the numbers from the committed curve readings and replay all fitted weights.

```sh
python -B research/replay_treatment.py
python -B research/verify_formulation.py --check-pypi
```

To check the numeric transcription, set `figure` to the image path described above and run from the study directory.

```sh
python read_figure.py "$figure" early
python read_figure.py "$figure" later
python figure_audit.py "$figure"
```
