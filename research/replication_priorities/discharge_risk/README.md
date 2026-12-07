# Can a discharge score prioritise COPD follow-up?

Among 1,593 people discharged after a COPD exacerbation in the two PEARL validation cohorts, **210/320 (65.6%)** in the high-risk group were readmitted or died within 90 days, compared with **307/757 (40.6%)** in the intermediate group and **110/516 (21.3%)** in the low-risk group. Reviewing everyone in the highest band would reach 210 of the 627 people who later had an event. The other 417 events occurred outside that band. The score uses previous admissions, pre-exacerbation breathlessness, age and right or left heart failure. [Echevarria et al., tables 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC5537524/) · [Counts and intervals](observed.csv)

## What did ParticleGAN add?

We trained the same ALZ Unified v17 formulation used in the [30-day analysis](../participant_decisions/README.md) on 824 earlier discharges, using only the published outcome counts in the three PEARL risk bands. This was a new fit for a different endpoint. The scores below weight each person equally. The 320-place capacity equals the size of the validation high-risk group. Tied predictions share places uniformly.

| Development-only forecast | Brier error (lower is better) | Expected future cases in 320 reviews |
|---|---:|---:|
| Same risk for everyone | 0.2390 | 126.0 |
| Observed rate in each PEARL band | 0.2157 | 210.0 |
| Band rates shrunk toward the overall rate | 0.2156 | 210.0 |
| ParticleGAN primary, binary readout | 0.2342 | 153.6 |
| ParticleGAN primary, continuous readout | 0.2303 | 210.0 |
| ParticleGAN challenger, binary readout | 0.2409 | 126.0 |
| ParticleGAN challenger, continuous readout | 0.2355 | 210.0 |

The primary binary readout assigned the same probability to the intermediate and high bands. Its paired Brier error exceeded the direct band rates by 0.0185 (approximate 95% interval 0.0122 to 0.0248). Both continuous readouts recovered the band order, with higher probability error than the direct estimates. These intervals condition on the fitted models and treat people as independent. The published cells combine temporal validation at the original hospitals with validation at four additional hospitals. Site-specific forecast errors and hospital clustering cannot be recovered from those cells. The authors revisited score weights using all cohorts. The band-rate forecasts here were fitted on the derivation counts alone, so this evaluates probability estimation conditional on the published bands. [All predictions](predictions.csv) · [Probability scores](scores.csv) · [Review yield and paired differences](reviews.csv)

## What could follow-up change?

In a separate 60-person randomized trial, outpatient pulmonary rehabilitation after discharge was followed by COPD readmission within three months in 2/30 participants, compared with 10/30 with usual care (reported odds ratio 0.15, 95% CI 0.03 to 0.72). A larger trial of a different programme that began during the first 48 hours of admission for chronic respiratory disease found higher one-year mortality with early rehabilitation (odds ratio 1.74, 95% CI 1.05 to 2.88). The programmes differed in timing, supervision, population and follow-up. Neither trial tested access determined by PEARL. Risk can flag a need for contact, while the benefit of assigning extra visits or rehabilitation by score requires an outcomes comparison. [Seymour et al., outpatient COPD trial](https://pubmed.ncbi.nlm.nih.gov/20435864/) · [Greening et al., inpatient trial](https://pubmed.ncbi.nlm.nih.gov/25004917/)

## Reproduction

[Table 4 counts](pearl.csv) retain the event count and denominator for every published score from zero to nine. The original low (0–1), intermediate (2–4) and high (5–9) bands are used. This retrospective analysis uses published outcomes. The prior settings, seeds, development-only event enrichment and sampling correction were carried forward without target tuning. Use the [pinned environment](../risk_readout/requirements.txt). Run from the repository root.

```sh
root=research/replication_priorities
data="$root/discharge_risk"
python3 -B "$data/cohort.py"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --data-dir "$data" --check-pypi || exit 1
  done
done
python3 -B "$root/participant_decisions/evaluate.py" --data-dir "$data"
python3 -B "$data/reviews.py"
```
