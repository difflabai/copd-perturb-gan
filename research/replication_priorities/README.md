# Which COPD add-ons would a two-place research shortlist miss?

[Can baseline walking distance select who benefits from added respiratory training?](rehabilitation_offers/README.md)

[Does a baseline six-minute walk identify persistent walking limitation after rehabilitation?](functional_checkpoint/README.md)

[What did shortening systemic steroids after a COPD exacerbation actually change?](shorter_course/README.md)

[How much time did home ventilation add before readmission or death?](time_before_event/README.md) [Uncertainty and timing of the gain](time_before_event/README.md#how-much-gain-is-supported)

[Did inspiratory training improve both walking and balance in the same people?](paired_rehabilitation/README.md)

[How many people on a triple inhaler avoided both an exacerbation and pneumonia?](joint_outcomes/README.md)

[When do local COPD outcomes improve a treatment forecast?](local_outcomes/README.md)

[Which COPD treatment effects carried into another trial?](treatment_forecasts/README.md)

[What can home ventilation achieve after a hypercapnic COPD admission?](home_ventilation/README.md)

[Does weak inspiratory pressure identify who gains walking distance from extra training?](inspiratory_training/README.md)

[Does starting varenicline in hospital help people with COPD stay off cigarettes?](cessation_after_admission/README.md)

[Did patients with newly diagnosed COPD feel better with specialist care?](case_finding/README.md#did-patients-with-copd-feel-better)

[Does a positive COPD screen lead to better care?](case_finding/README.md)

[Can a discharge score prioritise COPD follow-up?](discharge_risk/README.md)

[Can admission measurements identify COPD patients needing closer follow-up?](participant_decisions/README.md)

[Does the eosinophil signal persist when inhaled steroids are withdrawn?](marker_replication/README.md)

[Does blood eosinophil count distinguish the benefits and harms of adding an inhaled steroid?](pretreatment/README.md)

[How does adding an inhaled corticosteroid change pneumonia and exacerbation risk?](regimen_decisions/README.md)

[How well did BOREAS predict the people who had a severe attack in NOTUS?](clinical_events/README.md)

[Do dupilumab outcomes support choosing patients by smoking status?](external_populations/README.md)

[Testing dupilumab forecasts against trial responses and airflow subgroups](arm_sharing/README.md)

[Does dupilumab improve breathlessness as often as overall respiratory health?](daily_function/README.md)

[How many repeat attacks occurred in the first 90 days on dupilumab](early_visits/README.md)

[Mepolizumab after a COPD hospitalization](setting_evidence/README.md)

[Prospective MISSION forecast for dupilumab after hospitalization for a COPD exacerbation](prospective/README.md)

[Forecasts of exacerbations with and without COPD add-ons](background_risk/README.md)

[Blood eosinophils, steroid exposure and treatment failure after hospital admission](care_setting/README.md) · [Source-only calibration and later trial results](risk_readout/README.md)

The model’s confirmation-probability ranking selected dupilumab and benralizumab. It missed favorable exacerbation intervals for mepolizumab and ensifentrine. The same-drug probability ranking captured dupilumab and mepolizumab.

## What the randomized trials measured

BOREAS and NOTUS studied people with COPD, a smoking history of at least 10 pack-years, chronic productive cough, recurrent exacerbations despite maintenance inhalers, and blood eosinophils of at least 300/µL. At 52 weeks, adding dupilumab reduced moderate or severe exacerbations from 1.10 to 0.78 events per patient-year in BOREAS and from 1.30 to 0.86 in NOTUS. These differences amount to 32 and 44 fewer attacks per 100 patient-years. Serious adverse events were similar between groups in BOREAS. NOTUS left uncertainty about the difference in respiratory quality of life at week 52. [BOREAS](https://doi.org/10.1056/NEJMoa2303951) · [NOTUS](https://doi.org/10.1056/NEJMoa2401304)

A pooled analysis of the same 1,874 participants found fewer emergency-department visits or hospital admissions of any duration with dupilumab (rate ratio 0.62, 95% CI 0.43 to 0.90). Under the original, narrower severe-exacerbation definition, the rate ratio was 0.674 (0.438 to 1.037). Endpoint choice changes the certainty about hospital use. For treatment research in this population, measure recurrent attacks, urgent care and daily activity separately. Distinguishing the relative benefits of different add-ons for the same eligible patients would require a direct comparison. [Pooled emergency-care analysis](https://doi.org/10.1093/ajrccm/aamag227) · [Original pooled exacerbation analysis](https://pubmed.ncbi.nlm.nih.gov/39900091/)

## Does an elevated FeNO result improve the forecast?

In NOTUS, dupilumab recipients had about 49 fewer moderate or severe attacks per 100 patient-years among participants with baseline FeNO ≥20 ppb and 5.5 fewer in the remainder. These crude rate differences include recurrent attacks. Transferring the corresponding BOREAS subgroup rate ratio gave smaller errors in both groups than using its overall rate ratio. [Event counts, follow-up and model comparison](subgroups/README.md)

A Chinese matched cohort observed a lower dupilumab attack rate than the whole-trial forecast or either trial’s FeNO-based range. Its interval included all four forecasts and it lacked subgroup outcomes to validate a cutoff. [External clinical comparison](external/README.md)

## What fits in two review slots

The table counts programs with at least one separate trial whose lower 95% benefit limit cleared zero. Each drug counts once. Each column selects two of four drugs using only the anchor data. Expected counts average ties uniformly. A program with several trials has more opportunities to qualify. [Trial-by-trial counts and all-trials criterion](programs.csv)

| Ranking rule | By forecast effect | By forecast confirmation probability |
| --- | ---: | ---: |
| Same drug’s anchor trial | 2 of 3 | 2 of 3 |
| Zero effect | 1.5 of 3 | 1.5 of 3 |
| Gaussian prior | 2 of 3 | 2 of 3 |
| Empirical prior | 2 of 3 | 1 of 3 |
| ParticleGAN primary | 2 of 3 | 1 of 3 |
| ParticleGAN challenger | 2 of 3 | 1 of 3 |

Dupilumab alone met the source’s stricter two-trial test after adjustment. MATINEE independently supported mepolizumab. METREO’s nominally favorable interval had a multiplicity-adjusted P of 0.07 in the original trial. ENHANCE-2 measured exacerbations outside its primary lung-function testing hierarchy. The separate benralizumab RESOLUTE trial also had an interval spanning zero benefit on our analysis scale. At twice the anchor standard error the model’s probability shortlist found two of the three programs, showing its dependence on planned trial precision. [MATINEE](https://doi.org/10.1056/NEJMoa2413181) · [METREO](https://doi.org/10.1056/NEJMoa1708208) · [ENHANCE](https://doi.org/10.1164/rccm.202306-0944OC) · [RESOLUTE](https://clinicaltrials.gov/study/NCT04053634?tab=results)

## How to reproduce the comparison

The four-program panel was selected retrospectively. The source fits learned from anchor trials for three other drugs and updated the estimate with the target drug’s own anchor. The confirmation trials had distinct participants, and some sister trials ran concurrently. Their outcomes were public by the time this shortlist audit was designed. Here the probability is the chance of a follow-up trial clearing a specified lower confidence bound given a planned standard error. We set that standard error equal to the anchor’s for the table. The effect-ranking scale is negative log rate ratio for recurrent moderate or severe exacerbations during the reported follow-up. The treatments were tested in populations with different eligibility and background inhalers. [Frozen forecasts and fit instructions](https://github.com/difflabai/copd-perturb-gan/tree/002b193c9adbe0af17b5c3583fe09e03e373687a/research/trial_replication) · [Trial sources and statistical methods](https://github.com/difflabai/copd-perturb-gan/tree/002b193c9adbe0af17b5c3583fe09e03e373687a/research/replicated_benefit)

For the primary margin, results include budgets of one through four programs. At two slots we also vary the benefit margin, allow half or twice the anchor standard error and include additional trial evidence when available. The code enumerates ties to ten decimal places. The stricter two-trial result in the program file includes the anchor and applies a Holm adjustment across drugs. [All budgets and sensitivity results](coverage.csv) · [Individual scores and ranks](rankings.csv)

The 16 source fits used ParticleGAN 0.16.2 with the shared ALZ Unified v17 formulation, two seeds and two transport settings. Run the following from the repository root with Python 3. The audit checks the archived input hashes and reproduces all three tables offline. The manifest identifies the exact source commit and file for each input. [Source manifest](manifest.json) · [Shared formulation](inputs/formulation.json) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

```sh
python3 research/replication_priorities/audit.py --check
```
