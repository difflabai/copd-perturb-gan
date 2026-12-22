# How many more people felt better?

**Dupilumab is the clearest lead here for a particular group.** In two trials of people who still had frequent flare-ups on inhalers and had high blood eosinophils, we counted about **8 and 5 extra people per 100** with a meaningful improvement after one year. The second result is uncertain. Both trials showed fewer flare-ups. This is an [existing treatment](https://www.ema.europa.eu/en/medicines/human/EPAR/dupixent). Our search did not uncover a new use.

[Why people left](COMPLETION.md#two-other-treatments-worth-checking) is a separate check. More left for adverse events on dupilumab in NOTUS and fewer in BOREAS. Both gaps were uncertain.

![People per 100 meeting the survey target compared with placebo. Dupilumab had 8.4 and 4.9 more. Ensifentrine had 12.3 more and 4.9 fewer.](../../../docs/response.svg)

## How much change would people notice?

The St George’s Respiratory Questionnaire asks about breathing, activity and the impact of symptoms on everyday life. A drop of at least four points on its 100-point scale was the usual target for **one person**. We compared the fraction reaching that target in each arm. A difference of eight per 100 means eight more people reached it for every 100 assigned to the drug.

| At one year | Dupilumab | Placebo | Extra per 100, approximate 95% interval | Moderate or severe flare-ups per person per year |
| --- | ---: | ---: | ---: | --- |
| [BOREAS](https://www.nejm.org/doi/10.1056/NEJMoa2303951) | 241/468 | 203/471 | +8.4 (+2.0 to +14.7) | 0.78 vs 1.10 |
| [NOTUS](https://www.nejm.org/doi/10.1056/NEJMoa2401304) | 186/362 | 167/359 | +4.9 (−2.4 to +12.1) | 0.86 vs 1.30 |

Both trials tested 300 mg injected every two weeks on top of usual inhalers. Participants were current or former smokers with at least 10 pack-years of exposure. They had blood eosinophils of at least 300 cells per microliter, a productive cough for at least three months in the prior year, and at least two moderate flare-ups or one severe flare-up in that year. Their one-second exhaled volume after a bronchodilator was above 30% and at most 70% of predicted. Most used three inhaled medicines. Two were allowed if an inhaled steroid was unsuitable. [Who was included](https://doi.org/10.1016/j.chest.2025.01.029)

**Why the caution about the second trial?** Of 935 people in NOTUS, 721 had the opportunity to reach week 52. The [survey counts](https://www.ncbi.nlm.nih.gov/books/NBK624199/table/tr8269868382087082_ch01_t15/?report=objectonly) use those 721. The interval spans no difference. For the average score, the [registry](https://clinicaltrials.gov/study/NCT04456673?tab=results) gives P = 0.0068. Under the [planned order of tests](https://cdn.clinicaltrials.gov/large-docs/73/NCT04456673/SAP_001.pdf#page=40), an earlier lung function result in people with higher exhaled nitric oxide had to pass first. It [didn’t](https://www.medicines.org.uk/emc/product/8553/smpc). The trial’s main result on flare-ups still holds.

For BOREAS, the [registry](https://clinicaltrials.gov/study/NCT03930732?tab=results) lists 1.01 flare-ups per year with placebo. That does not match its own reported difference of 0.324 from 0.776 on treatment. We show the article’s 1.10 and preserve the posted value in [the source table](responders/outcomes.csv).

## What if we ask for twice as much improvement?

**We estimate about eight extra people per 100 in each trial at eight points.** We subtracted the [NOTUS counts](https://journal.chestnet.org/article/S0012-3692%2824%2903668-7/fulltext) from the [two-trial results](https://kclpure.kcl.ac.uk/ws/files/344889130/1-s2.0-S0012369225001424-main.pdf#page=7) to recover a separate estimate for BOREAS. At four points the subtraction gave 8.28 (8.10 to 8.45 allowing for rounding), consistent with the known 8.40.

| Minimum improvement | BOREAS extra per 100 from subtraction | NOTUS extra per 100 from counts |
| --- | ---: | ---: |
| 4 points | ≈8.3 | 4.9 |
| 8 points | ≈8.0 | 8.3 |
| 12 points | ≈7.2 | 9.5 |

The combined report counted missing assessments as failures in the eligible set. We assume the same people and classification rules in both reports. The [rounding ranges](responders/thresholds.csv) describe only the precision of subtraction. The two higher thresholds are exploratory. Someone meeting the highest threshold also counts in both other rows. This adds no new patients or independent trials.

## What prompted a safety check?

**The registry reports more deaths with dupilumab in NOTUS and one fewer in BOREAS.** In [NOTUS](https://clinicaltrials.gov/study/NCT04456673?tab=results) there were 14/469 versus 8/464 deaths from any cause, a difference of +1.26 per 100 (approximate 95% interval −0.77 to +3.40). In [BOREAS](https://clinicaltrials.gov/study/NCT03930732?tab=results) it was 8/469 versus 9/470, or −0.21 (−2.09 to +1.65). Our [analysis code](everyday_read.py) flags any comparison with at least one extra death per 100, two extra people with a serious event per 100, or a specific concern to follow up. These are prompts to check the evidence. Neither comparison establishes that the drug caused a death. The [registry safety windows](responders/events.csv) extend up to 98 days after the last dose. The [pooled paper](https://pubmed.ncbi.nlm.nih.gov/39900091/) reports adverse events leading to death, a different count.

**Other events.** Serious events affected 65/469 versus 74/470 in BOREAS and 65/469 versus 79/464 in NOTUS. Counts who did not finish were 28/468 versus 37/471 and 42/470 versus 43/465. Of these, 7 versus 9 and 14 versus 7 left because of adverse events. In the [combined safety data](https://www.regeneron.com/downloads/dupixent_fpich_04Aug2026.pdf#page=20) local reactions were more common on dupilumab (2.8% versus 0.6%). Safety counts follow actual treatment and can differ from the numbers assigned.

## Which other signals held up?

**Ensifentrine helped breathlessness more consistently than the broader survey.** The [two trials](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449067/) tested 3 mg by nebulizer twice daily in symptomatic current or former smokers with moderate to severe COPD. They could take one long-acting bronchodilator, with or without an inhaled steroid, or none. The separate breathlessness score favored ensifentrine by about one point at 24 weeks in each study.

| Four-point survey improvement at 24 weeks | Ensifentrine | Placebo | Extra per 100 | Odds ratio, 95% interval |
| --- | ---: | ---: | ---: | ---: |
| [ENHANCE-1](https://clinicaltrials.gov/study/NCT04535986?tab=results) | 58.2% of 474 | 45.9% of 281 | +12.3 | 1.49 (1.07–2.07) |
| [ENHANCE-2](https://clinicaltrials.gov/study/NCT04542057?tab=results) | 45.4% of 489 | 50.3% of 286 | −4.9 | 0.92 (0.66–1.29) |

The [second estimate](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/217389s000lbl.pdf#page=11) is compatible with benefit or harm. Serious events affected 32/477 versus 19/283 and 28/498 versus 17/291. The numbers not finishing were 79/479 versus 39/284 and 106/499 versus 73/291. Deaths through the 24-week safety period were 2/477 versus 4/283 and 4/498 versus 1/291. The first trial’s completion figures include a 48-week safety group. We use only its first 24 weeks for the serious events and deaths. [Sudden airway tightening and psychiatric reactions](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e6433c98-41a0-4f99-8f7f-d0e9db6e3f40) are important cautions. These trials can’t rank this drug against dupilumab.

**The choice of comparison matters.** For [indacaterol plus glycopyrronium](https://pubmed.ncbi.nlm.nih.gov/26177074/) we repeated the subtraction against each ingredient. At 12 weeks in [FLIGHT 1](https://clinicaltrials.gov/study/NCT01712516?tab=results) and [FLIGHT 2](https://clinicaltrials.gov/study/NCT01727141?tab=results), the gaps were **24.7 and 18.3 per 100** over placebo. They shrank to **2.4 and 9.3** over indacaterol and **7.7 and 11.2** over glycopyrronium. The same participants enter several comparisons. The trials tested 27.5/15.6 micrograms twice daily. The [European combination](https://www.ema.europa.eu/en/medicines/human/EPAR/ultibro-breezhaler) uses a different dose and schedule. See the [counts and serious events](responders/comparison.csv) for each comparison.

## Did ParticleGAN help?

**No advantage over a simple rule.** We held out whole groups of medicines. From the difference in survey scores, ParticleGAN got the direction right in **16 of 19** studies. So did a straight line. Our average miss was **3.67 people per 100** versus 3.33 with the line and 3.22 with a simple estimate using both groups’ averages.

For dupilumab the differences between average scores were **3.36 and 3.37 points**. ParticleGAN predicted 7.8 extra people improving per 100 both times. We counted 8.4 and 4.9. For ensifentrine it predicted +5.1 and +1.0 versus +12.3 and −4.9 observed. Similar averages can hide different numbers of people crossing the threshold.

We then [gave the model both averages](responders/arms/graded.csv). The average miss rose to **3.86** versus **3.22** with a straight line fitted to the group results. ParticleGAN missed seven of the ten gaps of at least five per 100. We used that number to test the predictions. It has no special clinical significance. All averages give each of the 11 groups of drugs equal weight. We wouldn’t fill a missing patient result with a prediction.

**What would change the decision?** A comparison on the same background inhalers reporting how many people had lasting relief, avoided a flare-up and stayed on the drug. We cannot get that overlap by adding the three totals. None of these results establishes repair of lung damage.

[Survey counts](responders/counts.csv) · [Other outcomes](responders/outcomes.csv) · [Study withdrawals](responders/flow.csv) · [Methods, forecasts and code](RESPONDERS_METHODS.md)
