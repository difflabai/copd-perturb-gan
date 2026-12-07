# Home ventilation after acute hypercapnic respiratory failure in COPD

**A history of two respiratory-failure admissions is an unvalidated rule for starting home noninvasive ventilation (NIV) at discharge.** In a Danish randomized trial, the early home NIV group spent an estimated 70 more days alive before another acute hypercapnic respiratory failure (AHRF) admission or death over one year. The approximate 95% interval ranged from 12 fewer to 152 more days. The trial stopped early with 55 participants, and its primary hazard ratio was 0.53 (95% CI 0.25–1.12). It compared starting at the index admission with usual care that allowed rescue ventilation. For people able to come off acute NIV, ATS guidance conditionally supports reassessing persistent hypercapnia two to four weeks after resolution. The evidence for this timing is low certainty. [Danish trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC10512815/) · [ATS guideline and exceptions](https://doi.org/10.1164/rccm.202006-2382ST)

## What happened during the Danish trial?

| Outcome over the first year | Home NIV (28 assigned) | Usual care (27 assigned) | NIV minus usual care |
| --- | ---: | ---: | ---: |
| AHRF admission or death, Figure 2 | 12 | 17 | −20.1 per 100 (95% CI −42.6 to +5.9) |
| Days alive before first AHRF admission or death | 254.6 | 184.3 | +70.3 days (approximate 95% CI −11.6 to +152.2) |
| Days alive, Figure 3 | 312.7 | 326.4 | −13.7 days (approximate 95% CI −65.6 to +38.1) |
| Deaths, Table 3 | 9 | 5 | +13.6 per 100 (95% CI −9.5 to +34.8) |
| Deaths, Figure 3 | 8 | 6 | +6.3 per 100 (95% CI −16.5 to +28.2) |
| Alive at one year after an AHRF admission | 3 or 4 | 12 or 11 | −33.7 or −26.5 per 100, pairing each mortality source across arms |

The figure curves have terminal censor marks and flat final plateaus. Their drops align with single-person increments and the printed risk sets from day 0 to day 350. Counts from figures assume complete event ascertainment through the final plateau. The mortality figure also gives one versus two deaths at day 90, while the table gives two versus one. Both versions were retained. Someone who was admitted and later died counts once in the composite. Subtracting all-cause deaths from that composite identifies survivors who had a severe recurrence. Time alive before the first AHRF admission includes time spent in hospital for other reasons. It is a different outcome from days at home. [Published Figures 2–3 and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10512815/) · [Figure readings](figures.json)

Both arms had severe COPD and substantial smoking exposure (median 46 and 50 pack-years). Thirteen controls went on to receive rescue home NIV after recurrent AHRF. Three assigned NIV discontinued before discharge. Eight subsequently opted for intermittent use, five of whom died during follow-up. Intermittent use was a post-randomization choice linked to symptoms and history. Comparing those eight with regular users would confound treatment tolerance and disease course. The trial found no clear improvement in the other secondary measures, including COPD Assessment Test and respiratory insufficiency questionnaire scores. [Danish trial and supplement](https://doi.org/10.1080/20018525.2023.2257993)

## How many people had another AHRF admission?

The 13 control crossovers document at least one recurrence each. At most 12 assigned NIV had a recurrence, since only 12 reached the broader AHRF-or-death endpoint. **Even setting the reported admission quartiles aside, this implies at least 5.3 fewer per 100 assigned NIV experienced an AHRF readmission in this sample.** Taking the reported quartiles into account yields 7–12 or 8–12 people in the NIV arm and 14–17 controls, depending on how quartiles were calculated. That allows 9.0–38.0 fewer per 100. These are bounds on the observed sample. Death limits the opportunity for readmission, and sampling uncertainty is substantial. Without either the rescue or quartile evidence, the mortality figure even permits a small difference in the opposite direction. [Source counts](denmark.json) · [Bounds and sensitivities](results.json)

Two inconsistencies matter for selecting patients. Table 1 reports 13/28 and 10/27 with at least two earlier AHRF admissions. It also gives a 75th percentile of one admission in each group. If those rows count the same events in the same year, at most seven people in either arm could have had two or more. Similarly, the methods permit rescue after at least two follow-up AHRF admissions, yet the control follow-up quartile permits at most six people with two or more, or seven allowing half-unit rounding. The publication does not reconcile these definitions. The calculations use the reported switch after recurrence as evidence of at least one event per crossover and do not assign 26 admissions to those 13 people. [Danish Tables 1 and 3 and rescue policy](https://pmc.ncbi.nlm.nih.gov/articles/PMC10512815/) · [Order-statistic calculation](order_stats.py)

Adjusting for admission history in a regression does not establish a larger treatment effect in people with that history. Table 2 gives a history-adjusted hazard ratio of 0.51 with a 95% interval of 0.24–1.07 and P=0.004. The paper does not explain how the P value relates to this coefficient. Its competing-risk analysis of AHRF gives an adjusted odds ratio of 0.30 (0.11–0.87). Neither model reports an interaction between history and treatment. Holding the published history counts fixed, we can allocate the severe recurrences and deaths in ways that reverse which history group benefits more. This remains true when the eight intermittent NIV users are assigned to the lower-history group according to the stated eligibility policy. [Pooled-arm constraints and example allocations in each randomized arm](results.json)

## What transfers to another hospital?

- **Netherlands, RESCUE.** Among people still hypercapnic more than 48 hours after acute ventilatory support, 65% on home NIV and 64% on standard care had a respiratory readmission or died by one year. Deaths were 30/101 and 29/100. Carbon dioxide improved, but the trial found no clear difference in daily activity or dyspnea. In Denmark, the broader respiratory-readmission-or-death totals are only partially identified. Across tested quartile conventions and rounding, 14–26 NIV recipients and 17–23 controls are compatible with the binary margins. Scoring the published Dutch percentages over these ranges leaves the ranking of arm-specific versus pooled forecasts uncertain. The Danish AHRF curve measures a narrower endpoint. [RESCUE](https://doi.org/10.1136/thoraxjnl-2014-205126) · [Development data](rescue.json)
- **Hong Kong.** A pilot comparing home NIV with CPAP after an acidotic exacerbation estimated 38.5% versus 60.2% recurrent AHRF requiring assisted ventilation or resulting in death by one year (log-rank P=0.039). Eight of 23 NIV recipients and four of 24 controls withdrew. These are time-to-event estimates. They do not give complete person counts or independently test a prior-admission cutoff. [Cheung trial](https://pubmed.ncbi.nlm.nih.gov/20392360/)
- **United Kingdom, HOT-HMV.** In 116 patients with persistent hypercapnia (PaCO₂ above 53 mm Hg) and hypoxemia selected two to four weeks after an exacerbation, adding home NIV to oxygen extended median time to any readmission or death from 1.4 to 4.3 months. Selection timing, severity, use of oxygen and endpoints differ across trials. They did not randomize the same patients to immediate versus delayed initiation. [HOT-HMV](https://pubmed.ncbi.nlm.nih.gov/28528348/)

**ParticleGAN did not improve the mortality forecast.** Both variants trained on RESCUE predicted a 31.3% one-year risk in each Danish arm. Direct Dutch arm rates (29.7% and 29.0%) gave lower Brier loss for both Danish mortality sources (0.1908 or 0.1911 versus 0.1932). The Dutch paper reports percentages and Kaplan–Meier methods for its primary composite, without explicit arm counts of first events. The model used the explicit mortality counts under the [frozen protocol](protocol.md). Four fits used ParticleGAN 0.16.2, verified against PyPI, with the original ALZ Unified v17 formulation, two seeds, 3,000 updates and 4,096 draws per arm. All network states and event draws reproduced. [Fits](fits/) · [ALZ formulation](../replication_priorities/inputs/formulation.json)

**What could resolve the selection question.** The investigators say deidentified data can be requested from January 1, 2027, subject to review and agreement. The proposed analysis needs assignment, prior AHRF dates distinguishing the index admission, post-discharge admissions by cause, rescue date, mortality date, follow-up and pre-treatment PaCO₂. Reconcile the two death counts first, then estimate randomized absolute differences by prior history with death as a competing outcome. The 55-person trial would still need an independent cohort with randomized treatment to validate an eligibility rule. [Data availability statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC10512815/) · [Registered primary outcome](https://clinicaltrials.gov/study/NCT01513655)

## Reproduction

From this directory, use the [training requirements](../replication_priorities/risk_readout/requirements.txt) for the model. Figure recovery uses Pillow. The evaluator uses NumPy and statsmodels. The figure script verifies the SHA-256 of each published image and checks every 50-day risk set. Its restricted-mean sampling intervals use the variability of truncated times under the displayed absence of early censoring. Moving every digitized event by one day in opposite directions changes the 70.3-day estimate to 69.3–71.4 days. A separate integration of the higher-resolution PDF figures reproduced all four arm means within one day. Binary group differences use Newcombe intervals. The bounds cover the stated count constraints and assumptions. The saved examples represent possible allocations, not participant records.

```sh
for variant in primary challenger; do
  for seed in 22 251; do
    python fit.py "$variant" "$seed"
  done
done
python read_figures.py
python evaluate.py
python verify.py
```
