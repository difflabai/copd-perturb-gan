# Did the dupilumab forecast transfer to patients treated in other clinics?

At Soochow University, 34 patients receiving dupilumab plus triple inhalers were propensity-matched to 34 receiving triple inhalers alone. Over the 24-week assessment, the annualized exacerbation rates were 0.49 versus 1.21 per patient-year. The adjusted incidence-rate ratio was 0.40 (95% CI 0.16–1.03). At least one attack was documented in 6/34 versus 12/34. The adjusted difference in FEV₁ was +0.12 L. The study reported mainly mild injection-site reactions. Nonrandom prescribing and the small, complete-follow-up cohort leave substantial uncertainty about benefit. [Soochow cohort, Tables 1–4](https://doi.org/10.2147/COPD.S614883)

| Forecast supplied with the clinic’s comparator rate | Forecast rate ratio | Projected treated attacks per patient-year |
| --- | ---: | ---: |
| Same drug’s trial anchor | 0.70 | 0.85 |
| Whole-trial ParticleGAN | 0.715 | 0.87 |
| Range across any mixture of the two BOREAS FeNO groups | 0.594–0.773 | 0.72–0.94 |
| Range across any mixture of the two NOTUS FeNO groups | 0.521–0.925 | 0.63–1.12 |

The observed treated rate of 0.49 fell below all four projections. All four corresponding ratio forecasts intersected the wide adjusted interval. To derive each range, assume that the two trial subgroup rate ratios hold in the clinic and standardize both treatment arms to the same population. The overall ratio must then be a weighted average of the two subgroup ratios, with weights proportional to comparator event burden. The target’s FeNO medians of 27 and 25 ppb do not determine those weights. The range is a sensitivity analysis over case mix and excludes sampling error in the trial estimates. Reporting only an overall clinic outcome also leaves the proposed 20 ppb selection rule untested. [Bounds and baseline comparisons](comparisons.csv) · [Source trial event counts](../subgroups/observed.csv)

Both Soochow arms required eosinophils ≥300/µL and recurrent exacerbations despite triple therapy. The clinic also accepted exposure to harmful particles other than tobacco and enrolled 24 never-smokers. Outcomes span a shorter follow-up than the trials, and ascertainment of acute exacerbations may differ from trial adjudication. Pretreatment severity, eosinophils and smoking status were among the matching variables. A treatment choice by FeNO would require comparative outcomes within FeNO strata in new patients. [Population, treatment and analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC13367367/)

A separate German multicenter cohort followed 99 treated patients for a median 11 months. Their mean annualized attack rate fell from 3.52 before treatment to 1.04 afterward, and the COPD Assessment Test score improved by an average 4.5 points. Forty-five percent had comorbid asthma. This describes change in patients receiving therapy. Without a concurrent comparator, regression to the mean, changes in care and differences in follow-up prevent a direct test of the randomized treatment effect. [German cohort](https://doi.org/10.1186/s12931-026-03940-8)

## Reproduce

From the repository root, the following command regenerates the comparisons in memory and checks them against the saved tables. The analysis reuses the frozen ParticleGAN 0.16.2 forecasts with the shared ALZ Unified v17 formulation.

```sh
python3 research/replication_priorities/external/evaluate.py --check
```
