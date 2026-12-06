# How much re-exacerbation risk can a five-day steroid course exclude?

In REDUCE, five days of systemic glucocorticoids for an acute COPD exacerbation met the trial’s noninferiority criterion against fourteen days. The 180-day time-to-event estimates were 37.2% and 38.4% with a difference of **−1.2 percentage points (95% CI −12.2 to +9.8)**. The investigators prespecified a 15-point margin and a corresponding hazard ratio of 1.515. The observed hazard ratio was 0.95 (90% CI 0.70–1.29) by intention to treat and 0.93 (0.68–1.26) per protocol. A service requiring a five-point or smaller possible excess would need more precise evidence. [REDUCE design](https://pubmed.ncbi.nlm.nih.gov/21136333/) · [Randomized trial](https://doi.org/10.1001/jama.2013.5023)

REDUCE enrolled current or former smokers with at least 20 pack-years presenting to Swiss emergency departments, excluded a history of asthma, and admitted 92% of participants. No smoking-status-specific treatment effect is estimated here. The five-day policy reduced mean cumulative prednisone exposure by 414 mg among participants with complete follow-up, from 793 mg to 379 mg. New or worsening hyperglycemia at discharge was reported in 56.9% and 57.4%, respectively. Infections occurred in 44 people in each arm, and 12 versus 13 people died during follow-up. The shorter course reduced drug exposure. The harm counts leave clinically relevant differences unresolved. [REDUCE, Tables 1–3](https://jamanetwork.com/journals/jama/fullarticle/1688035) · [Secondary estimates](secondary.csv)

The model used an earlier trial of three versus ten days of methylprednisolone during hospitalization for a severe exacerbation. Six of 17 versus five of 17 evaluable participants experienced a new exacerbation within six months. In REDUCE, 56/156 versus 57/155 intention-to-treat participants had a documented primary event. The corresponding crude difference is −0.9 points (unadjusted 95% CI −11.4 to +9.7). The trial's published 180-day estimates account for censoring and anchor the clinical interpretation above. [Sayiner trial](https://pubmed.ncbi.nlm.nih.gov/11243949/) · [REDUCE primary outcome](https://pubmed.ncbi.nlm.nih.gov/23695200/)

## What the earlier trial contributed

All four ParticleGAN fits used the earlier trial alone. The table gives their frozen forecasts and the performance after receiving outcomes from eight participants in each later-trial arm. Every possible random selection of those pilot participants was weighted by its exact probability. Evaluation used the other participants. Brier loss measures error in forecasting individual binary outcomes and RMSE measures error in the difference between arm risks. Lower values are better. Both metrics describe a single historical trial. [Frozen risks](priors.csv) · [Evaluation protocol](PROTOCOL.md)

| Method | Earlier forecast, reduced / continued | Brier loss | Risk-difference RMSE, percentage points |
|---|---:|---:|---:|
| ALZ primary | 32.1% / 32.1% | 0.24577 | 16.94 |
| ALZ challenger | 32.1% / 32.1% | 0.24577 | 16.94 |
| Earlier arms separately | 36.1% / 30.6% | 0.24579 | 17.07 |
| Earlier arms pooled | 32.9% / 32.9% | 0.24571 | 16.94 |
| Pilot only | — | 0.25601 | 22.16 |

The primary model missed the prespecified requirement to beat every updated baseline on both errors. Giving four historical observations of weight to each arm was a design choice. In an additional comparison on the same held-out records, the primary forecast left fixed had Brier loss 0.23311 against 0.24577 after updating. The corresponding risk-difference errors were 1.55 and 16.94 percentage points. Incorporating this small pilot added enough variability to worsen both measures. In other trials a fixed forecast may fail if the population, regimen or endpoint changes. [All pilot sizes and borrowing weights](validation.csv) · [Matched comparison with the fixed forecast](updating.csv)

The clinical risk intervals use the actual later-trial data. Simulated pilot allocations, seeds and generated draws add no independent clinical observations. The margin table shows the upper limit of the observed contrast against several tolerances. Its five-per-100 threshold is illustrative. [Observed contrast](clinical.csv) · [Tolerance thresholds](margins.csv)

## Reproduction

The two variants follow the ALZ Unified v17 settings for 3,000 updates with seeds 22 and 251, using ParticleGAN 0.16.2. Each study has a commit containing the earlier-trial fits and forecasts before scoring. These publications were public at study selection. Replay from the repository root in the reference Python 3.11 environment.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt scipy==1.16.0
python research/verify_formulation.py --check-pypi
python research/medication_reduction/forecast.py freeze
python research/medication_reduction/score.py
python research/medication_reduction/clinical.py
python research/medication_reduction/additional.py
```

To refit in a separate checkout, run `python research/medication_reduction/forecast.py fit VARIANT SEED` for each combination of `primary` and `challenger` with 22 and 251, then replay. [Earlier counts and sources](earlier.csv) · [Later counts and sources](later.csv)
