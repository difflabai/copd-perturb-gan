# Supported home care after a COPD admission

In a UK randomized trial of people admitted with a COPD exacerbation and a DECAF score of 0 or 1, the group offered hospital-level care at home spent a median of one day in hospital over 90 days. The usual-care group spent five. Readmissions were common in both groups. Mortality forecasts from ParticleGAN gave no basis for changing the trial's selection rule. The practical question for a respiratory service is whether it can deliver the visits and urgent reassessment used in the trial. [Randomized trial](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Study protocol](PROTOCOL.md)

![In-hospital mortality by DECAF score in two validation cohorts, and four randomized 90-day differences with confidence intervals](outcomes.png)

## Who received the service?

The investigators assessed 207 admitted patients with low DECAF scores. Fifty were ineligible and 37 declined. A separate 64 people already had same-day discharge planned before assessment. Of 120 randomized, two ineligible people assigned to home care were excluded within 30 minutes. The analysis retained the other 60 assigned to home and 58 assigned to the ward, including three assigned to home who stayed in hospital. Participants had at least 10 smoking pack-years and obstructive spirometry. Median exposure was 45 versus 44 pack-years, 27 versus 25 still smoked, and mean FEV₁ was 45.5% versus 42.1% predicted. Effects by cessation history were unavailable. [Eligibility and participant flow](https://doi.org/10.1136/thoraxjnl-2017-211197) · [CONSORT figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC6204956.1/thoraxjnl-2017-211197f01.jpg)

Respiratory nurses visited once or twice daily under consultant supervision. Patients could call the team at any time and return to hospital. For people with hypercapnia or acidaemia, the protocol specified overnight observation or resolution of acidaemia and completion of any acute noninvasive ventilation before transfer home. Coexisting illness requiring admission, long-term ventilation and inability to provide written consent were among the exclusions. Median home treatment lasted four days. Across 57 home episodes the team made 342 visits, 327 by respiratory specialist nurses. Staff spent a median of 7.2 hours per episode on visits including travel. At day 14, 54/60 and 51/57 respondents preferred home care for a similar future exacerbation. [Trial and service description](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Service protocol](https://pmc-oa-opendata.s3.amazonaws.com/PMC6204956.1/thoraxjnl-2017-211197supp003.pdf)

## Hospital use, survival and symptoms

Differences below are home minus ward. Intervals are 95% Newcombe risk-difference intervals computed from the published counts. CAT improvement means meeting the COPD Assessment Test's two-point threshold. [Trial tables 5–7](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Calculated endpoints](results.json)

| Outcome | Home | Ward | Difference in percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| Readmitted by 90 days | 22/60 | 23/58 | −3.0 (−19.9 to +14.2) |
| Emergency department contact after discharge | 29/60 | 26/58 | +3.5 (−14.1 to +20.8) |
| Died by 14 days | 0/60 | 0/58 | 0.0 (−6.2 to +6.0) |
| Died by 90 days | 1/60 | 1/58 | −0.1 (−7.6 to +7.3) |
| CAT improved at 14 days, observed | 37/60 | 33/57 | +3.8 (−13.6 to +20.9) |
| CAT improved at 90 days, observed | 28/54 | 20/55 | +15.5 (−3.0 to +32.6) |

During active home treatment two people returned to hospital for assessment and one stayed overnight. The trial counted these as escalations. Without identifiers, **22–25 of 60** had either an acute return or a later readmission, versus 23/58 subsequently readmitted under usual care. The home-minus-ward difference ranges from −3.0 to +2.0 points before sampling uncertainty. Counting only the overnight escalation gives 22–23 of 60. Ward patients were already in hospital during initial treatment, so the groups spent different amounts of time at risk of returning. Assigning both excluded home participants either outcome gives 22–24/62 for the published readmission definition. [Trial](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Overlap calculations](score.py)

The arms had different baseline DECAF mixes. A score of 1 was present in 43/60 versus 31/58. The paper gives no readmission-by-score table. Reweighting both arms to the combined 74/118 score-1 fraction gives a sharp possible risk-difference range of −14.4 to +12.8 points. We enumerated every allocation compatible with the published counts. The data do not establish that limiting home care to score 0 improves its effect. [Trial table 4](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Compatible subgroup effects](results.json)

Six home and three ward participants lacked the 90-day CAT. Across all assignments of those missing responses, the improvement advantage among the 118 analyzed is +7.0 to +22.2 points. The envelope of sampling intervals spans −10.6 to +38.2. Including the two ineligible randomized patients with unknown outcomes gives point bounds of +5.5 to +23.6. These are mathematical bounds on response status. Death prevents a subsequent symptom assessment. The observed median CAT changes were −3 and −1 points. Multiple imputation reduced the between-group difference from −2 to −1.5. The trial supports a possible symptom benefit with considerable uncertainty. [Trial table 6](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Supplementary table E11](https://pmc-oa-opendata.s3.amazonaws.com/PMC6204956.1/thoraxjnl-2017-211197supp004.pdf)

Davies and colleagues tested supported admission avoidance under separate clinical and social eligibility criteria. Of 583 screened, 192 qualified and 42 declined. Of 100 assigned to home care, nine required early admission and two died within 14 days after developing pneumonia. At three months, 37/100 versus 17/50 had been readmitted, and 9/100 versus 4/50 had died. Lung-function measurements showed no clear between-group difference. Pooling only three-month mortality as a sensitivity analysis gives a stratified risk difference of +0.5 points (approximate 95% interval −6.6 to +6.3). We used Mantel–Haenszel weights and independent-stratum score intervals. The two services selected different populations. An important mortality difference remains compatible with these trials. [Davies randomized trial and flow diagram](https://doi.org/10.1136/bmj.321.7271.1265)

## Bed capacity and cost

The home and ward medians over 90 days were 1 (IQR 1–7) and 5 (2–12) hospital days, respectively, with a published rank-test p value of 0.001. Means were 6.1 and 10.3 days. Of the mean difference of 4.2 days per allocated person, 2.9 days came from the index admission and 1.3 from the remaining period. Person-level covariance would be needed to calculate an interval for that remaining-period contrast. Fifty-three of 60 home-assigned people spent at most one initial day in hospital. [Trial table 5](https://doi.org/10.1136/thoraxjnl-2017-211197)

Average 90-day health and formal social care costs were £3,857.8 versus £4,873.5 in trial-era UK prices. The two-sided bootstrap interval for the £1,015.7 mean saving ranged from a £644.8 excess to a £2,735.5 saving. The prespecified one-sided upper bound of £312 excess exceeded the £150 allowance. The later £340 allowance was post hoc. At the observed means, bed costs fell £1,234.4 and all other costs together rose £218.7. A local service with the same non-bed costs would break even if each of the 4.2 freed bed days were worth about **£52**. With zero recoverable value per bed day, the residual expense would be £219 per allocated person. The value of released capacity and the cost of staffing the service locally determine whether the trial's point estimate translates. [Trial costing](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Cost components](trial.json)

## Could ML improve selection?

The original cohort provided score-specific counts for 920 people and 96 inpatient deaths. We used these counts alone to fit both ALZ Unified v17 settings and four simple comparators. We committed the predictions before external scoring. The publications were already available, so this is retrospective validation. The UK validation includes later admissions at two derivation sites and four additional hospitals. The second validation used an ICU cohort in Jamshoro, Pakistan. Its selection and mortality differ from those in the home-care trial. [Derivation study](https://doi.org/10.1136/thoraxjnl-2012-202103) · [UK validation](https://doi.org/10.1136/thoraxjnl-2015-207775) · [Jamshoro ICU validation](https://pmc.ncbi.nlm.nih.gov/articles/PMC6682392/)

| Forecast | UK Brier, all | UK Brier, scores 0–1 | ICU Brier, all | ICU Brier, scores 0–1 |
| --- | ---: | ---: | ---: | ---: |
| Training prevalence | 0.07144 | 0.01907 | 0.11346 | 0.03257 |
| Published score-specific frequency | 0.06633 | 0.01020 | 0.08779 | 0.02693 |
| Jeffreys-smoothed frequency | 0.06633 | 0.01023 | 0.08786 | 0.02687 |
| Logistic regression on capped score | 0.06680 | 0.01026 | 0.08654 | 0.02685 |
| Primary ParticleGAN at 3,000 steps | 0.06723 | 0.01024 | 0.08857 | 0.02708 |
| Challenger ParticleGAN at 3,000 steps | 0.06680 | 0.01019 | 0.08687 | 0.02706 |

Lower Brier scores mean smaller squared probability errors per person. Primary discrimination was 0.817 in the UK and 0.810 in the ICU, versus 0.822 and 0.809 for the published score-specific rates with scores 5–6 pooled. The primary predicted 0.66% risk at each of scores 0 and 1. Observed mortality in that group was 8/774 in UK hospitals (1.03%, 95% Wilson interval 0.52–2.03%) and 2/73 in the ICU (2.74%, 0.75–9.45%). The 750-step primary model gave the best overall UK Brier of its three checkpoints but assigned a much higher average risk to the UK low-score group (4.01%). At 1,500 and 3,000 steps that forecast fell to 0.66%. None of this justifies a different discharge threshold. [Frozen forecasts](forecasts.json) · [All checkpoint and threshold results](results.json)

| DECAF group considered for further assessment | UK deaths / people | Jamshoro ICU deaths / people |
| --- | ---: | ---: |
| 0 only | 0/255 | 1/35 |
| 0 or 1 | 8/774 | 2/73 |
| 0, 1 or 2 | 35/1,272 | 5/104 |
| All admissions | 132/1,725 | 21/162 |

Restricting UK assessment to score 0 would leave out 519 people who scored 1, eight of whom died under the care they received. Extending to score 2 would include another 498 people with 27 inpatient deaths. The trial did not randomize that group to home care. At either illustrative predicted-risk cutoff of 2% or 5%, the final primary model selects the entire score 0–1 group in both cohorts. Applying a 2% cutoff to the original score-specific frequencies selects score 0 alone. The randomized evidence supports freeing ward capacity in clinically eligible low-risk people who have access to the studied respiratory service. A prospective service comparison should record eligibility, reasons for declining, staffed visits, time to urgent reassessment, every return during treatment, and subsequent readmissions for the same person. [Trial eligibility](https://doi.org/10.1136/thoraxjnl-2017-211197) · [Score-specific counts and uncertainty](results.json)

## Reproduction

From this directory, run the commands below. Fits use Python 3.11 on CPU with the [reference environment](../replication_priorities/risk_readout/requirements.txt). Each fit checks the current PyPI release, wheel hash, installed package sources and ALZ formulation digest. The two configurations each use seeds 22 and 251, 3,000 updates and 4,096 final draws per condition per seed. Retraining reproduced every archived parameter, checkpoint risk estimate and draw. Source checks require requests, Beautiful Soup, lxml and Poppler. Scoring and its independent checks additionally use SciPy, scikit-learn, statsmodels, matplotlib and Pillow. [ALZ formulation used for these fits](../replication_priorities/inputs/formulation.json) · [Source tables](sources.py) · [Archived fits](weights/)

```bash
python -B sources.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed" || exit 1
  done
done
python -B forecast.py
python -B score.py
python -B verify.py
python -B figure.py
```
