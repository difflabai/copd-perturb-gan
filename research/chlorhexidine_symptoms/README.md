# Did chlorhexidine mouth rinse help people feel better with COPD?

**The eight-week trial found a respiratory health-status signal worth confirming. The daily symptom diaries gave little evidence of relief.** A larger randomized trial could enroll broadly among symptomatic people with COPD and measure both outcomes. The inference test found no basis to restrict enrollment by baseline questionnaire score. [Trial](https://doi.org/10.1136/bmjopen-2021-050271) · [Individual data](https://doi.org/10.5061/dryad.m0cfxpp37)

## What improved in the randomized comparison?

CLIMB assigned 24 people to chlorhexidine mouth rinse and 20 to matched placebo at one Minneapolis VA center. Mean FEV1 was 42% predicted, mean smoking exposure was 58 pack-years, 13 participants still smoked, and three were women. Participants had chronic productive cough or a recent COPD exacerbation. They were assigned 15 mL of 0.12% rinse or placebo twice daily for eight weeks. Four people assigned chlorhexidine discontinued, including one who never used it and three lost to follow-up. All placebo participants completed the trial. Its primary microbiota biomass outcome was inconclusive. Respiratory health and diary symptoms were registered secondary outcomes. [Study and participant flow](https://pubmed.ncbi.nlm.nih.gov/34903538/) · [Registration](https://clinicaltrials.gov/study/NCT02252588?tab=results)

| Documented eight-week improvement | Chlorhexidine | Placebo | Difference per 100 randomized (95% interval) |
| --- | ---: | ---: | ---: |
| At least 4 points on total SGRQ respiratory health status | 10/24 | 5/20 | +16.7 (−11.2 to +40.6) |
| At least 1 point on the breathlessness, cough and sputum diary (BCSS) | 7/24 | 6/20 | −0.8 (−27.0 to +24.4) |
| Both improvements in the same person | 3/24 | 1/20 | +7.5 (−12.8 to +26.5) |

All ten chlorhexidine questionnaire responders had a diary measurement. Seven fell short of one point of diary improvement. Counting only questionnaire completers gives 10/20 versus 5/20. Depending on the four missing outcomes, the randomized sample's questionnaire response difference ranges from +16.7 to +33.3 per 100. The confidence intervals also reflect sampling uncertainty. The individual thresholds were fixed for this analysis. [Patient-level observations](observations.csv) · [Response intervals](clinical_responses.csv) · [SGRQ interpretation](https://pubmed.ncbi.nlm.nih.gov/17136966/) · [BCSS interpretation](https://pubmed.ncbi.nlm.nih.gov/14665499/)

![Change in SGRQ and daily symptoms for each participant with both assessments](symptoms.png)

Among 40 questionnaire completers, the unadjusted mean difference favored chlorhexidine by 6.38 SGRQ points (95% CI 0.93 to 11.82). The active arm started with worse mean health status (49.2 versus 41.8). Adjusting for baseline gave a 6.22-point advantage (0.57 to 11.87). The activity domain alone gave 3.84 points (−3.24 to +10.92). The daily diary comparison in 37 people gave 0.28 points (−0.89 to +1.45), also baseline-adjusted. There was no objective exercise or lung-repair endpoint in this analysis. [Raw contrasts](clinical_means.csv) · [Adjusted contrasts](adjusted.csv)

Two reporting differences affect interpretation. On the trial paper's change-score scale, lower is better. Our reproduction of Table 5 gives −6.22 (−11.87 to **−0.57**), p=0.032. The printed upper limit is +0.57. The registered BCSS results also use different counts and values from the deposited participant changes and from Table 5. The deposited file reproduces the paper's diary analysis. The two reports refer to the same participants. [Table 5](https://doi.org/10.1136/bmjopen-2021-050271) · [Registry results](https://clinicaltrials.gov/study/NCT02252588?tab=results) · [Reconstruction](adjusted.py)

At week eight, 2/18 assessed chlorhexidine participants and 2/19 assessed placebo participants had at least one recorded oral adverse event. Six versus one lacked this assessment. Across the registry's reporting period, there were zero recorded serious events in both arms and other events in 2/24 versus 4/20. The small sample and missing visits limit the precision of the harm estimate. Three of 20 chlorhexidine completers and five of 20 placebo completers reported an exacerbation during follow-up. Eight weeks gives little information about prevention of future exacerbations. [Week-eight harms](harms.csv) · [Registry adverse events](https://clinicaltrials.gov/study/NCT02252588?tab=results) · [Trial Table 2](https://doi.org/10.1136/bmjopen-2021-050271)

## Could inference select participants for a confirmatory study?

We fit the models on 22 participants and forecast the response probability under each arm for 22 others, using only their baseline total SGRQ. Predictions and weights were committed before scoring the held individual endpoints. Among development participants, 3/12 active and 3/10 placebo had documented responses. Among held participants, the counts were 7/12 and 2/10. Assignment reveals one treatment outcome per participant. The test evaluates a selection rule through randomized groups. [Frozen protocol](PROTOCOL.md) · [Frozen individual forecasts](https://github.com/difflabai/copd-perturb-gan/commit/b77fdae) · [Held scoring](held_results.csv)

| Rule for allocating 11 of 22 places | Held Brier score (lower is better) | Estimated additional responses per 100 eligible vs a lottery (95% interval) |
| --- | ---: | ---: |
| ParticleGAN, prespecified primary | 0.409 | 0 (all participants tied) |
| Development arm response rates | 0.270 | 0 (all participants tied) |
| Arm-specific logistic regression | 0.265 | +5 (−16.7 to +24.2) |
| Worse baseline score first | 0.270 | −5 (−24.2 to +16.7) |

The primary model gave everyone zero response probability under both assignments, including on fresh inference. Its three checkpoints and the alternate setting all produced the same decision. The zero advantage is exact for this rule because it assigns the same weight as the lottery to every person. The logistic estimate is too imprecise to support preferential enrollment. Intervals are conditional on the training split and fitted rules. [All checkpoints and comparators](held_scores.csv)

**Why did the model miss every responder?** In the nine complete active-arm training pairs, measured change ranged from 16.33 points worse to 13.20 better. The two final primary generators produced only 0.98 to 2.62 points better across 8,192 draws. Neither reached the four-point threshold. In the placebo arm the measured range was 12.06 worse to 15.59 better, while all generated draws fell between 4.25 and 3.23 points worse. At most one held participant's baseline fell within the baseline range generated by any one fit. After seeing this failure we tried adding the observed training residuals back around the generated conditional means. This restored some response probability, but its 0.277 Brier score still trailed the empirical and logistic forecasts. [Measured and generated ranges](spread.csv) · [Exploratory residual correction](residual_check.csv)

## A treatment decision a larger trial could resolve

A confirmatory study could make eight-week total SGRQ the primary endpoint, retain the symptom diary as a key secondary endpoint and explicitly collect both even after rinse discontinuation. A later visit would test durability and document activity and exacerbations. With a four-point *between-group* target, pooled SD 8.50, two-sided alpha 0.05, 80% power and 15% loss, an equal-arm comparison would need about **85 people per arm**. Using SD 10 raises that to 118 per arm. A three-point target at the pilot SD requires 150 per arm. These are prospective design assumptions. The pilot gives no reliable individual treatment-selection rule or evidence of sustained benefit. [Planning assumptions and sensitivity](planning.csv)

## Reproduce the inference

The shared fitter verifies the current PyPI wheel and installed Python sources. ParticleGAN 0.16.2 used the byte-identical ALZ Unified v17 specification, both settings, seeds 22 and 251, and 3,000 updates. The 8 fits generate no additional patient observations. The commands download the verified trial file, compare refitted arrays with the archives and replay each table. [ALZ specification](../replication_priorities/inputs/formulation.json) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/chlorhexidine_symptoms/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/chlorhexidine_symptoms/fit.py /tmp/climb --jobs 8
python -B research/chlorhexidine_symptoms/predict.py /tmp/climb
python -B research/chlorhexidine_symptoms/evaluate.py /tmp/climb
python -B research/chlorhexidine_symptoms/adjusted.py /tmp/climb
python -B research/chlorhexidine_symptoms/spread.py /tmp/climb
python -B research/chlorhexidine_symptoms/plot.py /tmp/climb-symptoms.png
```
