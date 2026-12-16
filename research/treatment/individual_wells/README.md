# Did the missing lung tests change the answer?

**We recovered 125 gene readings for 45 medicines. For 31 we could look at two levels. None met the target twice.** Bupropion looked promising once. Only one of six comparisons that accounted for smoking history pointed the same way.

We went back to individual samples from the original gene experiment. Sometimes a sample passed the lab’s quality check even when its group did not. Each extra concentration had only one usable plate. We kept the [original verdicts](../exposure_gaps/current.csv) and used the individual results to decide what deserves another test.

## Why we’d put bupropion aside for lung repair

One of the 125 recovered readings crossed the gene threshold. It came from one lung cancer cell sample. **Five of six comparisons that account for smoking history pointed the other way.** That matters because the original gene pattern compared eight people with severe COPD and a smoking history with eight healthy nonsmokers.

| Question | What we found |
| --- | --- |
| Did the reading repeat? | At 0.04115 µM, one of three samples passed the source’s quality checks. The other two failed. At the other three concentrations in range no sample passed. |
| Was the original signal strong? | 0.122 compared with a threshold of 0.112. After subtracting the average of 20 solvent controls it was 0.125. With ParticleGAN’s reconstructed pattern it was 0.120 against 0.114. These all reuse one sample. |
| Did the next level agree? | At 0.12346 µM on the same plate the score fell to 0.009. That level exceeded our estimated free blood peak of 0.109 µM. |
| Did the signal survive the smoking check? | Only one of six scores was positive. Their median was −0.075. We required five positive scores and a median above 0.05. |
| Could cell growth explain it? | We have no matching growth observation within twofold. A separate experiment gave 98% and 100% of the control signal in the same line at 0.01 and 0.1 µM. Neither tests this exact reading. |

**Helping someone quit smoking is a separate question.** In a [randomized trial](https://pubmed.ncbi.nlm.nih.gov/11377644/) in people with COPD, 32 of 204 receiving bupropion and 18 of 200 receiving placebo reported sustained abstinence from weeks 4 to 26. Both groups received counseling. That result does not demonstrate repair. The [drug label](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=98d5977f-9b32-46db-bd36-a2c4d1b0710a&type=display) also describes active metabolites. This screen measured the parent drug only.

Of the 1,289 usable levels at or below the lower free blood estimate across all 529 medicines, ten crossed the new gene threshold. **None held up across the smoking comparisons.** Belinostat passed on the average at both of its original levels. Its individual plates were inconsistent and the upper level had a growth warning. The next useful evidence would be preserved growth and improved mucus clearance in airway tissue from people with comparable smoking histories.

[Smoking comparisons](other_views.csv.gz) · [Study design](../cessation/PATIENT_PLAN.md) · [Growth near the proposed levels](../growth_panels/proposed_readings.csv)

## How often did a good first reading hold up?

![In the lung, bone and brain searches, 8 of 19, 23 of 36 and 3 of 24 favorable first readings also cleared the target on the remaining plates.](../../../docs/plates.svg)

| Search | Levels with repeats | First looked promising | Other plates agreed | Within the blood range |
| --- | ---: | ---: | ---: | ---: |
| COPD | 2,531 | 19 | 8 of 19 | 0 of 1 |
| Osteoporosis | 1,791 | 36 | 23 of 36 | 3 of 5 |
| Alzheimer’s | 414 | 24 | 3 of 24 | 0 of 2 |

We picked the first plate by a fixed ordering of its identifier, then compared its result with the average gene pattern on the other plates. Each result here represents a **drug level** in a cell experiment. The last column looks only at first readings above the target within the lower estimate of the free drug level in blood. The numbers are too small to rank drugs. Two of 4,087 solvent wells also crossed the threshold.

For the 169 medicines that had an original pair, 116 still missed on repeated plates at the same levels. One had mixed readings. The other 52 lacked repeats at one or more originally selected levels. The earlier [quality check](../exposure_gaps/README.md#repeat-measurements) counted samples behind a published profile. This check asks what the plates themselves showed. Even when they agree, they share the same experiment.

## What changed across all three searches?

We recovered **162 readings for 61 drug and disease comparisons**, covering 57 distinct medicines. That gave us two concentrations to inspect for 45 of the 711 unresolved comparisons. Every one still lacked a repeat at one or both levels. No pair met the gene target twice, even when we allowed a single plate. Using ParticleGAN’s version of the disease pattern reached the same conclusion. These measurements all came from the same study. We still need evidence of benefit in people.

[Each medicine](review.csv) · [Individual results for open comparisons](open_levels.csv) · [Earlier pairs](original.csv) · [Planned tests](plans.csv) · [How often readings agreed](agreement.csv) · [Plan before scoring](https://github.com/difflabai/copd-perturb-gan/blob/94e67ab8e6d76e05da6a7284cdb1059c6d9313e3/research/treatment/individual_wells/PLAN.md) · [Reproduction](REPLAY.md)
