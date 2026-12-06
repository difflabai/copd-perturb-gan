# How often does dupilumab improve respiratory quality of life in eosinophilic COPD?

For people with COPD, recurrent exacerbations, blood eosinophils of at least 300/µL and chronic productive cough despite maintenance inhalers, BOREAS and NOTUS tested add-on subcutaneous dupilumab 300 mg every two weeks against placebo. Current and former smokers were eligible. Both studies replicated a reduction in the primary outcome of moderate or severe exacerbations (rate ratios 0.70 and 0.66). These recurrent-event rates answer a different question from the chance that a person feels a meaningful improvement. [BOREAS](https://doi.org/10.1056/NEJMoa2303951) · [NOTUS](https://doi.org/10.1056/NEJMoa2401304)

At 52 weeks, 241/468 dupilumab and 203/471 placebo recipients in BOREAS reached a four-point improvement in the St George’s Respiratory Questionnaire. The unadjusted difference was **+8.4 percentage points** (95% CI +2.0 to +14.7). BOREAS counted missing scores as nonresponse. In NOTUS the responder analysis included 721 of 935 randomized participants with an opportunity to reach week 52 by the cutoff after a positive interim analysis. The corresponding counts were 186/362 and 167/359, a difference of **+4.9 points** (−2.4 to +12.1). We reconstructed the unique integer counts from each registry’s one-decimal percentage and corresponding denominator. The adjusted registry responder odds ratios were 1.44 (1.10–1.89) and 1.16 (0.86–1.58). [BOREAS results](https://clinicaltrials.gov/study/NCT03930732?tab=results) · [NOTUS results](https://clinicaltrials.gov/study/NCT04456673?tab=results)

Standardizing the two randomized comparisons to the mix of the 1,660 participants in their responder analyses gives **6.9 additional responders per 100** (approximate 95% CI 2.1 to 11.6). The calculation weights each risk difference by its trial’s analyzed population and combines independent within-trial score intervals. It describes the reported responder populations. In NOTUS, assigning all 214 participants outside that analysis either outcome widens the sample risk difference to −19.1 through +26.6 points. The exclusion was tied to the trial cutoff. A separate pooled analysis of the continuous SGRQ scale reported a −3.4-point adjusted mean difference (95% CI −5.0 to −1.8). [Responder estimates and safety contrasts](details.json) · [Continuous SGRQ analysis](https://doi.org/10.1016/j.chest.2025.01.029)

A separate NOTUS conference analysis also gave nested response counts. At least an eight-point SGRQ improvement occurred in 155/362 versus 124/359, and a twelve-point improvement in 128/362 versus 93/359. The unadjusted differences were +8.3 and +9.5 percentage points. These exploratory thresholds describe the same 721 people. Their nominal comparisons do not supply independent confirmation, and neither was used to fit or choose a model. [NOTUS investigators’ threshold analysis](https://journal.chestnet.org/article/S0012-3692%2824%2903668-7/fulltext) · [Nested responder counts](notus_thresholds.csv)

In the registries’ safety populations, serious adverse events occurred in 65/469 versus 74/470 in BOREAS and 65/469 versus 79/464 in NOTUS. Deaths were 8 versus 9 and 14 versus 8, respectively. These comparisons leave uncertainty about uncommon harms. The evidence supports exacerbation prevention and a modest average increase in the chance of respiratory quality-of-life improvement in the studied population. The trials did not assess structural lung repair. [BOREAS safety](https://clinicaltrials.gov/study/NCT03930732?tab=results) · [NOTUS safety](https://clinicaltrials.gov/study/NCT04456673?tab=results)

## Can one cohort predict the treated rate in the other?

Each training fit used only one treatment arm of one cohort. Two binary coordinates record inclusion in the endpoint analysis and the reported event. We froze the source odds ratio and applied it to the other cohort’s placebo odds. That conditional forecast requires a local placebo event rate. We then restored the target treated count and repeated the test in reverse. The two directions reuse the same cohorts. [Design and advancement rule](PROTOCOL.md) · [ALZ Unified v17 settings](../patient_outcomes/formulation.json)

The two targets are BOREAS (0) and NOTUS (1). The observed treated rates were 51.50% and 51.38%. The absolute error is measured in percentage points. Each empirical treatment-effect reference and each model uses the same small-sample correction to its source rates.

| Forecast | Target 0 rate (%) | Target 1 rate (%) | Target 0 error (pp) | Target 1 error (pp) |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN primary odds ratio | 43.44 | 54.03 | 8.06 | 2.65 |
| ParticleGAN challenger odds ratio | 43.44 | 54.03 | 8.06 | 2.65 |
| Observed source odds ratio | 47.91 | 54.92 | 3.58 | 3.54 |
| Observed source risk ratio | 47.59 | 55.56 | 3.90 | 4.18 |
| Observed source risk difference | 47.95 | 54.90 | 3.55 | 3.52 |
| Source active-arm rate | 51.38 | 51.49 | 0.12 | 0.11 |
| Target placebo rate | 43.10 | 46.52 | 8.40 | 4.86 |

Neither variant beat every simple method on both measures in both directions. The lowest absolute errors came from source active-arm rate for target 0 and source active-arm rate for target 1. The binomial log loss also uses the observed target active outcomes. It evaluates the same binary prediction and supplies no independent replication. [Both scores in each direction](scores.csv) · [Advancement decision](decision.json)

Sixteen arm-specific fits used both ParticleGAN 0.16.2 transport settings and seeds 22 and 251. We counted 0 of 65,536 generated pairs with the event coded outside the analysis set. The transfer calculation conditions on generated inclusion. The mean in-training absolute error for the documented joint event rate at 300, 1,000 and 3,000 updates was 5.9, 3.6 and 2.3 percentage points, respectively. In BOREAS, the smoothed observed active-minus-placebo difference was +8.4 percentage points. The primary fitted difference was +7.5. The external comparisons above determine the model decision. [Checkpoint receipts and learning curves](fits) · [Source cohort 0 draws](draws0.csv) · [Source cohort 1 draws](draws1.csv)

At each fixed seed, changing the transport settings produced identical saved generator, critic and prior tensors in all eight comparisons in this study. Changing the seed changed tensors in each of the four cohort–arm fits. The two settings therefore give one distinct forecast per seed here. Across the 43 registered fit groups at the time of this audit, 56 of 86 same-seed comparisons were identical. [Checkpoint comparison](variant_audit.csv) · [Audited fit groups](variant_groups.txt)

## Reproduce

Use the Python 3.11 environment from the [arm-specific study](../arm_specific_response/README.md). The verifier checks the current PyPI release, published wheel, installed sources, training records and saved tensors. Run from the repository root.

```sh
python -B research/verify_formulation.py --check-pypi
for cohort in 0 1; do python -B research/clinical_response_replication/replicate.py prepare "$cohort"; done
for cohort in 0 1; do
  python -B research/clinical_response_replication/replicate.py freeze "$cohort"
  python -B research/clinical_response_replication/transfer.py predict "$cohort"
done
python -B research/clinical_response_replication/transfer.py score
python -B research/clinical_response_replication/outcomes.py
python -B research/clinical_response_replication/details.py
python -B research/clinical_response_replication/variant_audit.py
```

To repeat an individual fit, for example, run `python -B research/clinical_response_replication/replicate.py fit 0 comparator primary 22` in a separate checkout. The frozen prediction for target 1 uses cohort 0 weights and the target comparator table. The active target input is needed only for scoring.
