# Who gains quality of life after lung-volume-reduction surgery?

In former smokers with severe emphysema who completed rehabilitation, CT distribution and postrehabilitation exercise capacity changed the balance of surgery and medical care. The clearest case for specialist assessment was **upper-lobe-predominant emphysema with low exercise capacity**. At 24 months, 40/84 assigned surgery and 9/92 assigned medical treatment improved by more than eight points on the St George’s Respiratory Questionnaire (SGRQ). That is 378 additional responders per 1,000 (unadjusted 95% interval 249 to 493). The longer NETT follow-up in the same patients reported a five-year mortality risk ratio of 0.67 for this subgroup. [NETT Tables 2 and 3](https://doi.org/10.1056/NEJMoa030287) · [Longer NETT follow-up](https://pubmed.ncbi.nlm.nih.gov/16888872/)

| CT distribution and baseline exercise | Gained >10 W at 24 months, surgery vs medical | Improved >8 SGRQ points, surgery vs medical | 90-day deaths, surgery vs medical |
|---|---:|---:|---:|
| Upper-lobe, low | 25/84 vs 0/92 | 40/84 vs 9/92 | 4/139 vs 5/151 |
| Upper-lobe, high | 17/115 vs 4/138 | 47/115 vs 15/138 | 6/206 vs 2/213 |
| Other distribution, low | 6/49 vs 3/41 | 18/49 vs 3/41 | 7/84 vs 0/65 |
| Other distribution, high | 2/65 vs 2/59 | 10/65 vs 7/59 | 11/109 vs 1/111 |

Low exercise capacity meant at most 25 W for women or 40 W for men after rehabilitation. In the non-upper-lobe, low-exercise group, the SGRQ benefit was 294 per 1,000 (123 to 442) alongside 83 more early deaths per 1,000 (13 to 162). Even if all six surgical exercise responders also improved on SGRQ, at least 12/49 improved on SGRQ without reaching the exercise threshold. At most 3/41 medically treated participants did so. That establishes a sample difference of at least 172 per 1,000 for this response pattern. The overlap calculation is descriptive and carries no sampling interval. [All overlap bounds](clinical_details.json) · [Trial report](https://doi.org/10.1056/NEJMoa030287)

The four policy strata exclude the NETT high-risk group (FEV₁ ≤20% predicted plus homogeneous emphysema or carbon monoxide diffusing capacity ≤20% predicted). In that group 20/70 surgical patients and 0/70 medical patients died within 90 days. NETT derived its four subgroups after looking at outcomes. Functional outcomes were available by eligibility for 643 people in the four strata who were due for a 24-month assessment. The trial counted deaths and missed assessments as no improvement. Mortality covered all 1,078 randomized non-high-risk patients. Specialist assessment after rehabilitation also considers breathlessness, hyperinflation, imaging and comorbidity. [NETT](https://doi.org/10.1056/NEJMoa030287) · [NICE referral guidance](https://www.nice.org.uk/guidance/ng115/chapter/recommendations#lung-volume-reduction-procedures-bullectomy-and-lung-transplantation)

## Can the source outcome select treatment?

At the illustrative requirement of 100 additional quality-of-life responders per 1,000 operations, both ParticleGAN variants selected medical care in every group. The empirical exercise rule selected both upper-lobe groups. Halving the exercise differences selected only upper-lobe, low-exercise patients (27% of the target population). Standardized to 1,078 non-high-risk patients, the latter rule yielded an estimated 102 additional SGRQ responders per 1,000, or 75 after the illustrative burden deduction (simultaneous interval 4 to 133). Its estimated 90-day mortality difference was −1 per 1,000 (−24 to +23). Uniform surgery gave a higher net point estimate, with an estimated 37 additional early deaths per 1,000 (−54 to +122). These quality-of-life and mortality results refer to different follow-up periods and remain separate. Using the 643-person functional cohort’s stratum weights gave 104 additional SGRQ responders per 1,000 for the half-effect rule. The subgroup definitions and both functional outcomes came from the same trial.

| Source rule | Selected option at the stated threshold | Target benefit per 1,000 vs uniform control | Benefit after illustrative burden per 1,000 (simultaneous 95% bounds) |
|---|---|---:|---:|
| Empirical source rates | Surgery in both upper-lobe groups | +218.4 | +152.6 (-1.6 to +285.6) |
| ParticleGAN primary | Medical care in all groups | +0.0 | +0.0 (+0.0 to +0.0) |
| ParticleGAN challenger | Medical care in all groups | +0.0 | +0.0 (+0.0 to +0.0) |
| Half the source difference | Surgery in upper-lobe, low-exercise group | +101.8 | +74.9 (+4.0 to +133.5) |
| No added benefit | Medical care in all groups | +0.0 | +0.0 (+0.0 to +0.0) |
| Uniform medical | Medical care in all groups | +0.0 | +0.0 (+0.0 to +0.0) |
| Uniform surgery | Surgery in all four groups | +266.2 | +166.2 (-89.4 to +386.2) |

Benefit is an additional SGRQ responder on the target endpoint. An exact zero in the table means both rules assign everyone identically. The burden is an illustrative preference per operation. The confidence bounds use a simultaneous family of exact binomial intervals for target arm risks. They can be much wider than the single unadjusted contrasts above. Risk weights use the four randomized strata. Transport to those enrolled too late for functional assessment assumes similar within-stratum response. [All threshold results](policy_values.csv) · [Direct comparisons against each uniform treatment](uniform_comparisons.csv) · [Absolute forecast errors by option](effect_transfer.csv)

In the upper-lobe, low-exercise group, the source exercise benefit was 29.8 percentage points. The primary model estimated 2.8 points. One of its two seeds produced zero exercise responders across all eight arm-by-stratum conditions. [Source estimates](source_estimates.csv) · [Fit records](fits)

**Exploratory readout check.** After seeing the frozen choices, we rescaled each continuous draw from the −1/+1 encoding to the event-probability scale, clipped to [0, 1] and averaged. The primary estimate of the exercise benefit in upper-lobe, low-exercise emphysema rose from 27.8 to 95.7 per 1,000. The recorded source difference was 297.6 per 1,000. Both variants still chose control at the stated threshold. [Readout results](readout.csv)

## Reproduce

The two variants use released ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, seeds 22 and 251, 3,000 updates per fit and 4,096 draws per seed and condition. Each fit uses only the earlier or proxy event counts. A source arm’s binary outcomes are fully summarized by its events and denominator. The model receives no additional person-level predictors. This analysis was designed retrospectively with the published trial results available. [Protocol](PROTOCOL.md) · [Source counts](development.csv) · [Target counts](evaluation.csv) · [Model configuration](../patient_outcomes/formulation.json)

From the repository root, the integrated replay loads the four trained checkpoints and regenerates eight result files. A fresh fit in a separate checkout uses `python -B research/clinical_decision_transfer/train.py fit primary 22` with single-threaded BLAS.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```
