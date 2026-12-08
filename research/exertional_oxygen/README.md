# Can a COPD walking test identify who benefits from ambulatory oxygen?

**Keep the continuous oximetry trace.** In a Swiss rehabilitation clinic, 22 of 28 people walking on room air reached SpO₂ of 88% or lower on a second walk. Five of those 22 finished above 88%. The first walk’s minimum identified 21 of the 22, compared with 18 using its end reading. The walks were only 30 minutes apart. This result concerns how to measure exertional desaturation. To determine whether someone benefits from oxygen at home, the outcome has to include how they feel and function while using it. [Paired walk data](https://doi.org/10.5061/dryad.gmsbcc2n7) · [Repeat agreement](repeat_agreement.csv) · [Walking trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC8326679/)

![Left, five of 28 people walking on room air ended their repeat walk above 88% after reaching 88% or lower. Right, six of 13 people who had no acute response to oxygen experienced a later quality-of-life benefit in a separate randomized trial.](walking_and_home_oxygen.png)

## What the model predicted

When only spot readings from the first visit are available, can a model allocate a limited number of repeat monitored walks better than prioritizing the lowest end reading? We froze individual predictions before scoring each participant's repeat walk. All 28 room-air participants were held out in turn in groups of seven. Every training fold contained 21 other people. The inputs were starting and ending SpO₂ on the first walk and FEV₁ percent predicted. The 21 participants already using oxygen during both walks contributed only to a separate evaluation. [Protocol](PROTOCOL.md) · [Frozen forecasts and weights](https://github.com/difflabai/copd-perturb-gan/commit/e966002c1d2ae0bc388f059a7e35380b9f6e8635)

| Priority rule | Low walks found in 14 room-air slots | Mean absolute error in repeat minimum, SpO₂ points | Low walks found in 10 on-oxygen slots |
| --- | ---: | ---: | ---: |
| Lowest first end reading | 14 | 1.86 | 10 |
| Ridge regression | 14 | 1.80 | 10 |
| Five most similar training participants | 13.60 | 2.92 | 10 |
| ParticleGAN, prespecified final checkpoint | 13.26 | 3.01 | 9 |
| Uniform allocation | 11 | — | 8.10 |
| Lowest first continuous minimum, when available | 14 | 1.29 | 10 |

Fractional counts are expected yields when randomly breaking a tie for the last slots. The final model assigned its maximum estimated risk to 19 of the 28 room-air participants, so it could barely distinguish among the highest priorities. Its difference from the end-reading rule was −0.74 low walks (paired participant bootstrap 95% interval −2.33 to 0). The end-reading rule reached the maximum possible yield at this budget. With 21 slots, ParticleGAN found 20, the end reading found 19.33 and the prior continuous minimum found 21. At 750, 1,500 and 3,000 updates, the model found 11.41, 14 and 13.26 with 14 slots. Fresh sampling from the frozen weights yielded the same final priority allocation. The prespecified criterion for adopting the model failed. With just four training folds from one clinic, the intervals describe variation in the evaluated people at fixed forecasts. [All models, budgets and calibration](performance.csv) · [Paired differences](paired_yield.csv) · [Fresh inference](fresh_inference.csv)

## What the readings missed

On the first room-air walk, the end reading missed 3 of 21 people who crossed the 88% threshold. On the repeat walk it missed 5 of 22, including the same three people. Four of ten people whose first end reading was above 88% had a low repeat minimum. Of the 21 people already using oxygen, 17 reached the threshold on repeat and two of those ended above it. Their assigned oxygen flow ranged from 1 to 10 L/min and stayed fixed for both walks. These records cannot estimate an individual oxygen treatment effect. [Within-walk measurements](spot_and_trace.csv) · [First end readings above 88%](normal_first_end.csv)

Both tests occurred near discharge from inpatient rehabilitation. The participants had GOLD II–IV COPD. In the room-air group, FEV₁ ranged from 23% to 75% predicted and the 27 reported smoking histories ranged from 3 to 138 pack-years. The file lacks individual cessation status, saturation time series and duration below threshold. Median recorded artifact duration was 55.5 seconds on the first room-air walk and 39 seconds on the repeat. Only three repeat room-air walks had no recorded artifact. A transient minimum therefore needs trace-quality review. At cutoffs of 87% and 89%, repeat end readings missed 3 of 20 and 5 of 23 low minima, respectively. [Dataset and codebook](https://zenodo.org/records/4768528) · [Threshold sensitivity](spot_and_trace.csv)

The randomized intervention was whether the assessor walked with the participant. In the room-air group, people walked an average of 9.4 m less with an assessor, with no mean difference in minimum SpO₂ and a −0.13-point difference in end Borg breathlessness. Across both groups, five walked at least 30 m less with an assessor and one walked at least 30 m further. Standardize accompaniment when comparing distance over time. [Paired results by randomized order](paired_accompaniment.csv)

## Did people benefit from oxygen at home?

Eaton and colleagues assigned oxygen and compressed air in blinded order, six weeks each, to people with COPD and exertional desaturation outside long-term resting oxygen criteria. Among 41 completers of 50 randomized, 28 walked at least 54 m further or reported at least one Borg point less breathlessness on oxygen during acute testing. Twenty-three had a meaningful improvement in at least one Chronic Respiratory Questionnaire (CRQ) domain over the longer assessment. The trial reported the overlap and whether people wished to be considered for continued treatment. [Trial, Table 3 and clinical preference](https://doi.org/10.1183/09031936.02.00301002)

| Acute test | People | Later CRQ benefit | Later CRQ benefit and wanted oxygen |
| --- | ---: | ---: | ---: |
| Responded | 28 | 17 | 12 |
| Did not respond | 13 | 6 | 2 |

Restricting home evaluation to the 28 acute responders would have missed **6 of 23** people with a later CRQ benefit, including **two** who also wanted oxygen. Among acute responders, 17/28 experienced later benefit (61%, Wilson 95% interval 42–76%). Among acute nonresponders, 6/13 experienced it (46%, 23–71%). Selecting 28 at random would reach an average of 15.7 later responders in this same cohort, with a central 95% range of 13–19. Of 34 with either kind of response, 14 declined consideration for continued treatment and 11 cited acceptability or tolerability. Preference was unreported for the seven with neither response. These are calculations from the published counts and exclude the nine withdrawals. [Extracted counts](home_trial_counts.csv) · [Gate performance and uncertainty](home_trial_results.csv)

Nonoyama and colleagues tested home benefit repeatedly in an independent group. Among 27 completers of 38 enrolled, mean laboratory endurance rose from 4.6 to 7.0 minutes with oxygen. At home, only **2/27** met the prespecified breathlessness criterion across three blinded oxygen–placebo pairs. One participant improved by 1.9, 0.9 and 2.8 CRQ dyspnea points across the three pairs. The group mean difference was +0.22 (95% CI −0.03 to +0.47), below the 0.5-point threshold. This trial used repeated improvement in one domain, a stricter outcome than Eaton’s improvement in any domain. [Randomized N-of-1 trial, Tables 2–3](https://doi.org/10.1164/rccm.200702-308OC)

**Treatment decision.** The walking records support retaining the minimum and the signal quality during exercise. The randomized results argue against making a response on a single exercise challenge a prerequisite for investigating daily-life benefit. A treatment-benefit model needs individual oxygen and comparator periods linked to baseline measurements, breathlessness during usual activities, equipment burden and willingness to continue. The Swiss records cannot supply those labels. ATS conditionally suggests ambulatory oxygen for severe exertional room-air hypoxemia in COPD. Eligibility for long-term oxygen in severe *resting* hypoxemia is a separate decision. [ATS home oxygen guideline](https://pmc.ncbi.nlm.nih.gov/articles/PMC7667898/)

## Reproduce

Run from this directory with the [project dependencies](../../requirements.txt). The public data and codebook are downloaded and hash-checked. All 16 fits reproduced from a second download. The fit checks the current PyPI wheel and its installed source, then uses the same ALZ Unified v17 configuration (SHA-256 starts with `d05242cc`). ParticleGAN was **0.16.2** for this run. The two settings yielded identical arrays at matched fold and seed, so the 16 fits represent eight distinct fitted states. The prediction script draws from the learned joint distribution and uses the 128 closest generated profiles per person. Replaying all archived weights reproduced the original draws and individual predictions. Commands below verify the archived outputs. [PyPI release](https://pypi.org/project/particlegan/0.16.2/) · [Shared formulation](../replication_priorities/inputs/formulation.json)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
walking_cache=/tmp/copd-walk-oxygen
python -B fit_walks.py "$walking_cache" --jobs 4
python -B forecast_walks.py "$walking_cache"
python -B score_walks.py "$walking_cache"
python -B redraw.py "$walking_cache"
python -B home_response.py
python -B figure.py "$walking_cache"
```
