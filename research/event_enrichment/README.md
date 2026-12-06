# How reproducible is the absolute exacerbation benefit of nebulized ensifentrine?

Across two 24-week trials, about five to six fewer people per 100 experienced a moderate or severe COPD exacerbation on nebulized ensifentrine than on placebo. Both estimates came from symptomatic patients receiving at most one long-acting bronchodilator.

ENHANCE-1 and ENHANCE-2 tested nebulized ensifentrine 3 mg twice daily against placebo. Participants were aged 40–80, had smoked at least 10 pack-years, had symptomatic moderate-to-severe COPD and post-bronchodilator FEV₁ of 30–70% predicted. Eligible background treatment included no long-acting bronchodilator, a LABA or a LAMA, with or without inhaled corticosteroids for the single bronchodilator groups. Both trials excluded concurrent LAMA–LABA therapy. Only 26% and 21% of participants, respectively, had a COPD exacerbation in the preceding 15 months. [ENHANCE report](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449067/) · [FDA review, Table 25 and its interpretation](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2024/217389Orig1s000IntegratedR.pdf#page=54)

ENHANCE-1 recorded 42 versus 40 moderate or severe exacerbations and ENHANCE-2 recorded 52 versus 53. Individuals could contribute more than one event. The 24-week annualized event-rate ratios were 0.64 (95% CI 0.40 to 1.00) and 0.57 (0.38 to 0.87). Time-to-first-event hazard ratios were 0.62 (0.39 to 0.97) and 0.58 (0.38 to 0.87). These exacerbation analyses fell outside the multiplicity-controlled hierarchy. At week 24, the mean TDI breathlessness difference was +1.0 units (95% CI 0.6 to 1.5) and +0.9 (0.4 to 1.4), respectively. The health-status differences on SGRQ were −2.3 (−4.3 to −0.3) and −0.5 (−2.7 to 1.7). The evidence supports modest average breathlessness relief and suggests fewer exacerbations in these trial populations. The trials leave the incremental benefit on dual or triple maintenance therapy uncertain. [Trial outcomes, Tables 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449067/) · [FDA review](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2024/217389Orig1s000IntegratedR.pdf#page=54)

## Randomized outcomes

The event was at least one moderate or severe exacerbation. The table counts participants and reports pointwise Newcombe 95% intervals for absolute differences.

| Trial | Active | Placebo | Active minus placebo, percentage points (95% CI) |
| --- | ---: | ---: | ---: |
| ENHANCE-1 | 38/477 | 36/283 | −4.8 (−9.6 to −0.4) |
| ENHANCE-2 | 46/498 | 45/291 | −6.2 (−11.3 to −1.5) |

## Does enrichment improve the external forecast?

We trained on the first trial, froze each estimate, and scored it against the second. The ordinary and enriched fits share the ALZ Unified v17 architecture, optimizer settings, 3,000 updates and two seeds on ParticleGAN 0.16.2. The enriched fit gives every observed event eight times its usual training weight. We divide the generated odds by eight to correct for that change. The saved learning curves measure error against each fit’s own training distribution. Corrected clinical risks are evaluated separately. The models see aggregate arm counts, with no individual predictors. The source and target populations can differ in ways the counts cannot capture. [Protocol](PROTOCOL.md) · [Shared formulation](../patient_outcomes/formulation.json)

| Source-only forecast | Predicted active event rate | Predicted placebo event rate | Absolute effect error (percentage points) | Mean log loss |
| --- | ---: | ---: | ---: | ---: |
| Observed arm rates | 7.97% | 12.72% | 1.47 | 0.37146 |
| Smoothed arm rates | 8.05% | 12.85% | 1.43 | 0.37122 |
| Common source risk | 9.74% | 9.74% | 6.23 | 0.37746 |
| Separate models, ordinary | 6.24% | 12.69% | 0.22 | 0.37434 |
| Separate models, enriched | 8.09% | 12.37% | 1.94 | 0.37182 |
| Joint model, ordinary | 10.84% | 10.84% | 6.23 | 0.37498 |
| Joint model, enriched | 8.92% | 8.92% | 6.22 | 0.38038 |

The primary enriched model missed the prespecified requirement for an advantage. Compared with observed arm rates, its absolute treatment-effect error changed by +0.5 percentage points and its mean log loss changed by +0.00037 (conditional 95% CI -0.00033 to +0.00106). Against the ordinary separate models its error changed by +1.7 points and its loss by -0.00251 (95% CI -0.00611 to +0.00108). Lower values favor enrichment. One target trial informs this comparison. [All fits and benchmarks](scores.csv) · [Paired loss intervals](comparisons.csv)

Source-arm reconstruction was as follows (active 7.97% observed, 6.24% estimated under ordinary sampling and 8.09% after correcting the enriched estimates / control 12.72% observed, 12.69% estimated under ordinary sampling and 12.37% after correcting the enriched estimates). The [source fit table](source_fit.csv) records positive draws before correction and the actual participant denominator in each arm.

When given the external placebo count, the enriched source odds ratio predicted a treated event rate of 10.32%. The empirical odds ratio predicted 9.88%, and assuming no treatment effect gave 15.58%. The observed treated risk was 9.24%. These forecasts use extra comparator information unavailable to the source-only methods. [Comparator-anchored scores and risk difference and ratio benchmarks](anchored_scores.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md) from the repository root. The prepare step reconstructs weighted training rows from the original counts. Freeze needs only the source trial and its saved models. Anchor needs the target comparator. Score requires the target active arm.

```sh
python research/verify_formulation.py --check-pypi
python research/event_enrichment/train.py prepare
python research/event_enrichment/evaluate.py freeze
python research/event_enrichment/evaluate.py anchor
python research/event_enrichment/evaluate.py score
```

To retrain the active-arm enriched primary seed-22 fit, run `python research/event_enrichment/train.py fit enriched active primary 22` after preparing the inputs.
