# How much exacerbation prevention does twice-daily acetylcysteine deliver in milder COPD?

Two Chinese trials tested oral N-acetylcysteine 600 mg twice daily. In PANTHEON, the annual total exacerbation rate fell from 1.49 with placebo to 1.16 with treatment in moderate-to-severe COPD. In a later mild-to-moderate population, placebo recipients had 0.72 attacks per year and treated participants had 0.65. Carrying forward the first trial’s absolute benefit would overstate the observed difference by 26 attacks per 100 person-years. [PANTHEON](https://pubmed.ncbi.nlm.nih.gov/24621680/) · [Mild-to-moderate COPD trial](https://doi.org/10.1038/s41467-024-51079-1)

PANTHEON reported 497 versus 641 exacerbations among 482 analyzed participants per arm over one year (rate ratio 0.78, 95% CI 0.67 to 0.90). Its original endpoint used symptom criteria. The later trial randomized 968 participants with FEV₁ at least 50% predicted, and 924 contributed to the exacerbation analysis. Of these, 156 had never smoked. The trial also included former and current smokers, and its result cannot establish a smoking-specific response. Only 656 completed the full two years. Treatment, follow-up, attack ascertainment and case mix matter when comparing rates. [PANTHEON outcome definitions](https://www.sciencedirect.com/science/article/pii/S095461111930006X) · [Later trial, methods, population and follow-up](https://pmc.ncbi.nlm.nih.gov/articles/PMC11442465/)

For the later trial’s coprimary total-attack endpoint, the adjusted rate ratio was 0.90 (95% CI 0.80 to 1.02). Held at the observed placebo rate, this corresponds to 7.2 fewer attacks per 100 person-years (interval from 1.4 more to 14.4 fewer). The design assumed an absolute difference of 23 per 100 person-years. For the other coprimary endpoint, the between-arm FEV₁ change was +16 mL (95% CI −69 to +100). The secondary moderate/severe exacerbation rate was 0.34 versus 0.45 (adjusted rate ratio 0.76, 95% CI 0.64 to 0.90). That implies 10.8 fewer moderate or severe attacks per 100 person-years (conditional interval 4.5 to 16.2). The rate of severe attacks alone was similar. The primary outcome and severity subset can move differently because the total also includes mild attacks. [Endpoint definitions and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC11442465/)

At twice-daily scheduling, each year of treatment entails roughly 730 administrations. The point estimate for moderate or severe attacks translates to about 9.3 treatment-years per episode prevented across a population. This is an average recurrent-event calculation. Individual probabilities, actual adherence and the benefit of preventing a hospitalization are separate quantities. In the safety analysis, the investigators reported 40 versus 31 serious adverse events among 464 exposed participants per arm, and three versus five deaths. The trial does not establish improved spirometry, prolonged survival or repair of smoking-related injury. [Treatment burden at four benefit thresholds](burden.csv) · [Trial safety report](https://pmc.ncbi.nlm.nih.gov/articles/PMC11442465/)

## Does treatment delay a first attack or identify who benefits?

The source workbook contains a separate event/censoring history for each endpoint in the 464 treated and 460 placebo participants who contributed exacerbation data. Across 730 days, the estimated gain in time before a first moderate or severe attack was **13.1 days** (pointwise 95% CI −20.2 to +46.4). For a first attack of any severity it was **−4.2 days** (−41.7 to +33.3). At two years there were an estimated 5.7 fewer people with a first moderate or severe attack per 100 (−1.1 to +12.6). An intervention can reduce recurrent episodes without clearly delaying a first episode. These randomized-arm estimates integrate Kaplan–Meier survival curves, assume independent censoring within arm, and include only the exacerbation analysis set. Death as a competing event cannot be identified from the event indicators. [Restricted mean days and risk differences](time_effects.csv) · [Numbers at risk and arm estimates](time_by_arm.csv) · [Publisher source data](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM4_ESM.xlsx)

For moderate or severe exacerbations the reported rate ratio was **0.71 in ever-smokers and 1.13 in never-smokers**. The approximate ratio of these ratios was 0.63 (95% CI 0.40 to 0.99). We calculated this exploratory interaction from rounded subgroup confidence limits using independent disjoint-stratum estimates. Its unadjusted P value was 0.046 and its Holm-adjusted P value was 0.79 across 18 interactions (six modifiers and three endpoints). The strongest interaction, GOLD stage for total attacks, had adjusted P=0.11. These data do not establish a smoking- or stage-based treatment rule. The workbook and the published Figure 4 both give 442 treated attacks in ever-smokers and 75 in never-smokers, totaling 517 against 497 overall. The smoking strata’s moderate/severe counts reconcile (204 + 43 = 247). The maintenance-medication strata also contain a discrepancy for treated moderate/severe episodes (37 + 220 = 257 versus 247 overall). All control counts reconcile. We retained the published estimates and flagged both discrepancies. [All interaction and reconciliation checks](subgroup_comparisons.csv) · [Original Figure 4](https://www.nature.com/articles/s41467-024-51079-1/figures/4)

## Can the earlier trial predict the absolute benefit?

We supplied the comparison trial’s observed placebo frequency and withheld its treated outcome from the calculation. The results below use **fewer exacerbations per 100 person-years**. Each model prediction is the median of the previously frozen distribution after translation to the new baseline. The uncertainty scale assumes the new trial has the index trial’s precision. The observed benefit was **7.00**.

| Forecast | Predicted benefit | Absolute error |
| --- | ---: | ---: |
| No effect | 0.00 | 7.00 |
| Same absolute benefit | 33.00 | 26.00 |
| Same relative effect | 15.84 | 8.84 |
| Half the log relative effect | 8.41 | 1.41 |
| ParticleGAN primary | 13.35 | 6.35 |
| ParticleGAN challenger | 13.68 | 6.68 |

The primary ParticleGAN did not improve on all four simple comparators. One intervention pair cannot establish a general ranking. The patient-outcome weights use the same Alzheimer’s Unified v17 formulation and ParticleGAN 0.16.2. No model was refit or tuned on these outcomes. The public trial data were available during the retrospective design. [Case-level scores](scores.csv) · [Frozen forecasts and sensitivity to placebo frequency and precision](forecasts.csv) · [Decisions at three illustrative benefit thresholds](thresholds.csv) · [Protocol](PROTOCOL.md)

## Reproduction

From the repository root, the integrated replay recreates the original ParticleGAN distributions and then runs this study. The study can also be rerun from the recorded distributions.

```sh
python research/absolute_benefit/forecast.py
python research/absolute_benefit/score.py
python research/absolute_benefit/burden.py
python research/absolute_benefit/time_course.py
```

To rebuild the aggregate life table and subgroup inputs, download the publisher workbook in the source manifest and supply its path with `time_course.py --from-workbook PATH`. Extraction verifies its SHA-256. [Source and attribution](workbook.json)
