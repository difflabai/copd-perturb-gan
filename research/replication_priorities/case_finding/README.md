# Does a positive COPD screen lead to better care?

CAPTURE uses a five-item questionnaire with selective peak-flow testing. Its developers used random forests to select questions in a case-control sample. In subsequent US primary-care validation, **53 of 110** people with previously undiagnosed, clinically significant COPD screened positive. The other 57 screened negative. Of 532 people flagged, 479 fell outside the study’s case definition. Some of these individuals had symptomatic respiratory disease and could still benefit from evaluation. This is a different population and treatment decision from [post-discharge follow-up](../discharge_risk/README.md). [Derivation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5363964/) · [Prospective diagnostic study, table 2](https://jamanetwork.com/journals/jama/fullarticle/2801317)

## How many assessments would the original performance imply?

We applied the reported development sensitivity and specificity to the **observed** case mix of 110 cases and 4,215 others. This conditional calculation tests how well the original performance transported at a known prevalence. The development group was enriched for known COPD and included milder disease among controls. The prospective study required spirometric obstruction and either reduced FEV1 or a recent respiratory illness. Only 44.6% of validation participants had ever smoked, so these estimates describe the full study population.

| Rule in 4,325 people | Flagged for assessment | Cases detected | Cases missed | Case probability if flagged |
|---|---:|---:|---:|---:|
| Original sensitivity and specificity at validation prevalence | 1,022 | 99 | 11 | 9.7% |
| Original rule as actually observed in validation | 532 | 53 | 57 | 10.0% |
| Broader cutoff explored in the validation paper | ≈955 | ≈74 | ≈36 | 7.8% |

The percentage of flagged patients with COPD matched closely even as the model overestimated detections by 46 and nearly doubled the expected workload. The broader cutoff would require about 423 more assessments to find about 21 more cases. Its counts are approximate because its published sensitivity and specificity were rounded. The cutoff was explored in the validation cohort. [Observed counts](validation.csv) · [Reported test characteristics](performance.csv) · [Recalculated referrals](referrals.csv) · [Broader cutoff, eTable 3](https://jamanetwork.com/journals/jama/fullarticle/2801317)

## What changed after identification?

In the CAPTURE cluster-randomized implementation trial, 100 primary care practices received COPD education with or without disclosure of the screening scores and CAPTURE training. Among 387 screen-positive patients, the reported difference on the composite of testing, diagnosis, prescribing or referral was 4.0 percentage points (95% CI −6.9 to 15.0). Respiratory illness and hospitalisation outcomes showed no clear improvement. This tested the consequences of sharing a screening result in practice. [CAPTURE implementation trial](https://pubmed.ncbi.nlm.nih.gov/39715575/)

UCAP tested a more intensive treatment pathway. After case finding and a new spirometric diagnosis, participants were randomized to pulmonologist and educator care or usual primary care. Among those with COPD, there were **0.46 versus 1.01 participant-initiated respiratory health-care events per person-year** (130 and 128 participants respectively, incidence rate ratio 0.46, 95% CI 0.31 to 0.67). That corresponds to 55 fewer visits or other qualifying events per 100 person-years. It counts repeat events, not distinct patients. Hospitalizations were uncommon in the full mixed asthma/COPD trial (rate ratio 0.71, 95% CI 0.17 to 2.99). The study evaluated management after detection. It cannot establish the benefit of universal screening or the effect of prescribing any particular inhaler. [UCAP randomized trial, figure 2](https://www.nejm.org/doi/full/10.1056/NEJMoa2401389)

For a prospective evaluation, the actionable comparison is a confirmed diagnosis followed by access to respiratory care. Record completed assessments, missed cases, treatment uptake, patient-initiated visits, scheduled service contacts and hospital admissions. A higher detection rate by itself cannot establish clinical benefit.

## Reproduction

Run `python3 -B research/replication_priorities/case_finding/evaluate.py` from the repository root. It reconstructs the observed classification from four cells and compares it with two sets of reported operating characteristics at the same case mix. The published CAPTURE model supplies the screening rule. The earlier discharge ParticleGAN estimates concern 90-day readmission or death and do not estimate undiagnosed COPD.
