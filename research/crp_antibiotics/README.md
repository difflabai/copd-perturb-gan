# CRP testing during a COPD flare

Offering point-of-care C-reactive protein (CRP) testing in UK general practice led to **22 fewer initial antibiotic prescriptions per 100 consultations**. Patients also reported less antibiotic use over four weeks. At two weeks their COPD health status met the trial's criterion for noninferiority. This supports testing alongside clinical assessment for flares like those in PACE. The trial excluded people needing urgent referral, those with suspected pneumonia and those with a history of respiratory failure or mechanical ventilation. [PACE primary report](https://doi.org/10.1056/NEJMoa1803185) · [Eligibility and intervention](https://www.ncbi.nlm.nih.gov/books/NBK555179/)

## What changed for patients

Counts are people with the outcome divided by people assessed. Differences are percentage points for CRP-guided care minus the comparison strategy. The descriptive 95% Newcombe intervals use the published counts and omit practice clustering. PACE also reported a practice-adjusted odds ratio of 0.31 for first-visit prescribing (95% CI 0.21 to 0.45) and 0.31 for four-week reported use (0.20 to 0.47). [PACE full trial tables](https://www.ncbi.nlm.nih.gov/books/NBK555180/) · [CATCH primary report](https://doi.org/10.1183/13993003.02014-2018)

| Setting and outcome | Comparator | CRP-guided | Difference (95% CI) |
| --- | ---: | ---: | ---: |
| UK primary care, prescribed at first visit | 225/323 | 155/325 | −22.0 (−29.1 to −14.4) |
| UK, prescribed by four weeks | 252/316 | 185/313 | −20.6 (−27.5 to −13.5) |
| UK, reported taking antibiotics for the flare by four weeks | 212/274 | 150/263 | −20.3 (−27.9 to −12.4) |
| Dutch hospital, started antibiotics within 24 hours | 55/119 | 32/101 | −14.5 (−26.7 to −1.6) |
| Dutch hospital, initial or later start during admission | 74/119 | 53/101 | −9.7 (−22.4 to +3.3) |
| Dutch hospital, treatment failure by day 30 | 53/119 | 46/101 | +1.0 (−12.0 to +14.0) |

PACE retained 649 of 653 randomized participants after three withdrew data consent and one was randomized in error. Four-week use was missing for 50/324 usual-care and 62/325 CRP participants. Assigning every missing response to the least favorable outcome for testing still yields 0.2 fewer users per 100 in these 649 people. Across all assignments of missing responses, the difference ranges from 34.7 fewer to 0.2 fewer per 100. These are sample bounds. Sampling uncertainty still applies. [Trial flow and Table 7](https://www.ncbi.nlm.nih.gov/books/NBK555180/)

Among 563 assessed participants, the adjusted two-week Clinical COPD Questionnaire difference was −0.19 (90% CI −0.33 to −0.05). Lower scores mean better health. The upper limit was below the prespecified worsening margin of +0.30. The four-week pneumonia estimate was much less precise (adjusted odds ratio 1.57, 95% CI 0.28 to 8.84). Severe events and the consequences of withholding antibiotics for a particular patient remain uncertain. [PACE clinical results, Table 8](https://www.ncbi.nlm.nih.gov/books/NBK555180/)

In CATCH, 19/64 and 21/69 initially untreated participants later started antibiotics during their admission in the symptom-guided and CRP groups, respectively. The estimated reduction therefore narrowed as the admission progressed. Some participants had already received antibiotics before enrollment. The primary endpoint counts starts under the trial strategy. Table 2, its accompanying text and the failure curve agree on the arm counts for day 30. The abstract reverses the arm percentages. [CATCH, chapter 2, Tables 1–2 and Figure 2](https://www.nvalt.nl/wetenschap/proefschriften/copd/_/Proefschriften%20COPD/Prins%20-%20Biomarkers%20in%20stable%20and%20acute%20exacerbations%20of%20COPD.pdf#page=36)

## What the forecast learned

The training data were the first-day CATCH prescribing counts in 220 admissions. The input supplied from PACE was its usual-care prescribing rate of 69.66%. The held-out quantity was the CRP-guided prescribing rate, **47.69%**. Both ALZ settings gave the same hard event rate to the two Dutch strategies in each seed. Their transferred forecast therefore equaled usual care. The simple proportional reduction from CATCH predicted **47.75%**. The primary model failed the advancement rule. One independent contrast gives limited evidence about how closely the proportional reduction will travel again. [Frozen design](PROTOCOL.md) · [Source coefficients](coefficients.json) · [All results](results.json)

| Forecast using the UK usual-care rate | Predicted UK guided prescribing | Absolute error, points | Brier score |
| --- | ---: | ---: | ---: |
| Dutch risk ratio | 47.75% | 0.06 | 0.24947 |
| Dutch absolute difference | 55.12% | 7.43 | 0.25499 |
| Dutch odds ratio | 55.34% | 7.64 | 0.25531 |
| ParticleGAN primary, challenger and zero change | 69.66% | 21.97 | 0.29772 |

Without the UK control input, the Dutch guided-arm count alone predicted 31.68%. The raw primary and challenger forecasts were 36.67% and 35.83%. Each fit used the published ParticleGAN 0.16.2 wheel and the ALZ Unified v17 formulation, verified before fitting. Both seeds ran for 3,000 updates. All network states and 4,096 draws per arm per fit replayed. Public findings were known when choosing these studies. The repository records the protocol and the fitted transfer rules before extraction of the UK guided count. [Reference ALZ formulation](../replication_priorities/inputs/formulation.json) · [Archived weights and draws](weights)

## Where testing changes a decision

PACE clinicians could weigh the test alongside symptoms. They prescribed antibiotics to 79/241 tested participants with CRP below 20 mg/L, 32/38 at 20–40 and 36/38 above 40. In a prespecified subgroup analysis, the reduction in four-week use appeared in people with two or three of increased breathlessness, sputum volume and sputum purulence. With just one feature the adjusted odds ratio was 1.30 (95% CI 0.60 to 2.81). The interaction across feature counts had p < 0.001. This concerns prescribing and use. It leaves open which individuals get a recovery benefit from antibiotics. PACE reported 190 current and 328 former smokers among 560 with smoking status recorded. [PACE, Tables 3 and 16 and Figure 6](https://www.ncbi.nlm.nih.gov/books/NBK555180/)

CATCH used a threshold of 50 mg/L, with repeat CRP within 24 hours, against a symptom-based antibiotic protocol. Eligible patients had a smoking history of at least 10 pack-years. Mean FEV1 was 45–46% predicted and suspected pneumonia was excluded. An exploratory count applying both rules to the recorded findings in all 220 admissions gives 81 meeting the CRP threshold and 117 with purulence plus another cardinal symptom. That is 36 fewer recommendations overall. The tables omit the within-person overlap, so 36 to 198 people could have had differing recommendations. Outcomes under both choices for the same individual remain unknown. [CATCH, chapter 2, Table 1 and eligibility supplement](https://www.nvalt.nl/wetenschap/proefschriften/copd/_/Proefschriften%20COPD/Prins%20-%20Biomarkers%20in%20stable%20and%20acute%20exacerbations%20of%20COPD.pdf#page=36)

A placebo-arm analysis of 152 outpatients with milder COPD found that CRP of at least 40 mg/L predicted failure without antibiotics. Estimating who benefits requires randomized antibiotic-versus-placebo outcomes within the same marker groups. A separate hospitalized doxycycline trial found no significant interaction with baseline CRP. The next decision-changing analysis would use both randomized arms with pretreatment CRP and sputum findings, hold out practices, and score recovery, rescue antibiotics and hospital admission separately. [Outpatient placebo-arm analysis](https://pubmed.ncbi.nlm.nih.gov/23807094/) · [Randomized inpatient doxycycline trial](https://doi.org/10.1164/rccm.200906-0837OC)

## Reproduction

From this directory, install the [shared training dependencies](../replication_priorities/risk_readout/requirements.txt). The first two commands verify the saved coefficients and scores. Refitting also checks the installed package sources against the latest PyPI wheel and compares every archived array. The optional final command uses Poppler to check the transcriptions against the [CATCH dissertation](https://www.nvalt.nl/wetenschap/proefschriften/copd/_/Proefschriften%20COPD/Prins%20-%20Biomarkers%20in%20stable%20and%20acute%20exacerbations%20of%20COPD.pdf) and the [PACE full report](https://njl-admin.nihr.ac.uk/document/download/2032172).

```bash
python forecast.py
python score.py
for variant in primary challenger; do
  for seed in 22 251; do
    python fit.py "$variant" "$seed"
  done
done
python verify_tables.py /path/to/catch.pdf /path/to/pace.pdf
```
