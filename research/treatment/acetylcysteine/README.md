# Which COPD flare-ups account for the acetylcysteine result?

**The narrowest lead is repeat flare-ups that require extra treatment without a hospital stay.** In one trial, we found 3.9 to 16.6 fewer of these per 100 people with acetylcysteine. This assumes the same attack has the same date in two records. A conflicting subtotal weakens that result. The trial found no clear benefit on total attacks or lung function. [How we counted](TIMING.md)

**Test the burden of repeat treated attacks in people who already had a flare-up in the past year.** Two observations support that question. In a [two-year trial in China](https://www.nature.com/articles/s41467-024-51079-1), later episodes accounted for 72% of the observed difference in moderate or severe attacks. In a separate breakdown by prior history, most of the difference came from the smaller group with a previous flare-up. Whether these were the same people is unknown.

![Among 464 on NAC versus 460 on placebo, 23.9 versus 34.8 later attacks per 100. The estimated first-event curves overlap early.](episodes.png)

The trial tested oral N-acetylcysteine (NAC) 600 mg twice daily against placebo in mild to moderate COPD. **Neither primary outcome showed a clear benefit** on total flare-ups or FEV₁. The secondary, adjusted moderate or severe rate was 0.34 vs 0.45 per person-year, rate ratio 0.76 (95% CI 0.64–0.90). A moderate event involved a visit to escalate treatment or antibiotics or systemic steroids at home. A severe one required hospitalization. “Treated” below combines those two grades. People could also take their usual drugs for mild events.

## How much came from later events?

Our [prespecified calculation](PROTOCOL.md) subtracts the number with at least one event in [Supplementary Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM1_ESM.pdf#page=18) from the episode total in [Figure 4](https://www.nature.com/articles/s41467-024-51079-1/figures/4) using the [source tables](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM4_ESM.xlsx). This assumes identical follow-up and definitions across figures within each arm.

| Full observed study | NAC, 464 people | Placebo, 460 people | Difference per 100 people |
|---|---:|---:|---:|
| All treated episodes | 247 | 314 | −15.03 |
| First treated episode | 136 | 154 | −4.17 |
| Additional treated episodes | 111 | 160 | −10.86 |
| People with at least one severe episode | 41 | 41 | −0.08 |
| Severe episodes including repeats | 51 | 53 | −0.53 |

These are crude counts over varying follow-up. The difference in **moderate** episodes was −14.50 per 100. There were also 6.27 **more mild** episodes per 100. We cannot infer that NAC shifted any one person's attack to a milder grade. The data give no distribution of episodes within people, so 111 further episodes need not imply 111 people with a repeat. There is no valid recurrence confidence interval from these totals alone. [All counts](counts.csv)

For the first treated event, we estimate **11.6 extra days without an event** through day 700 (95% bootstrap interval −21.1 to +42.9). The analogous result at one year was −0.2 days (−14.3 to +13.3). By day 700 the estimated risks were 33.5% vs 37.7%, difference −4.25 percentage points (−11.04 to +2.48). There were 210 and 183 still under observation and at risk just before day 700. Independent censoring matters. Assigning opposite outcomes to everyone lost before day 700 gives extreme differences from −30.9 to +22.4 points. [Times and risks](contrasts.csv) · [People at risk](participants.csv) · [Hazard ratios](hazards.csv)

## Which population deserves a closer look?

The following standardization was added after scoring. People reporting a previous exacerbation comprised 92/464 in the NAC arm and 108/460 on placebo. Giving each arm the pooled mix of histories, 200 with and 724 without a prior exacerbation, reduced the gap to 12.41 fewer episodes per 100.

| Previous year | NAC treated episodes / people | Placebo treated episodes / people | Contribution to the gap per 100 |
|---|---:|---:|---:|
| At least one flare-up | 83 / 92 | 154 / 108 | −11.34 |
| None reported | 164 / 372 | 160 / 352 | −1.07 |

This comparison does not adjust for observation time. The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM1_ESM.pdf) reports a prior attack in 23/151 vs 40/161 withdrawals. In those with a previous flare-up, each arm recorded **26 severe episodes**. A larger absolute reduction in people at high risk can occur even when the relative effect is the same. [History calculations](history.csv)

The ratio of published rate ratios with vs without prior exacerbations was 0.73 (approximate 95% CI 0.51–1.04). For use vs no use of baseline COPD medication it was 0.78 (0.49–1.26). Ever vs never smoking gave 0.63 (0.40–0.99) but the smallest of six Holm-adjusted P values was 0.28. The source classified all three subgroup questions as exploratory. **No validated rule for choosing recipients emerged.** [All six approximate interactions](interactions.csv)

Two of [36 count checks](splits.csv) fail. The NAC treated counts by baseline medication add to 257, ten above the overall 247, and all attacks by smoking add to 517, twenty above 497. The other five subgroup partitions reproduce each overall total. Substituting 257 only as a stress test still leaves 68% of the treated gap in later events. Using the dates of first events narrows what can be inferred about repeat moderate attacks. [Check the assumptions](TIMING.md) [Bounds and sensitivity](bounds.csv) · [Questions for the investigators](CLARIFICATION.md)

## Is there an independent reason to test this?

In [PANTHEON](https://pubmed.ncbi.nlm.nih.gov/24621680/), a separate one-year trial in moderate to severe COPD, time to a first exacerbation was inconclusive overall. Times to the second and third were longer on NAC. The [full report](https://www.farmayala.com/wp-content/uploads/2024/01/Estudio_N-acetylcysteine_001.pdf#page=4) gave a rate ratio of 0.83 (0.69–0.99) for events requiring systemic corticosteroids or antibiotics. Hospital admissions involved 33 vs 36 people. Timing there concerned all exacerbations, so this supports the question indirectly.

From the [first three event curves in PANTHEON](pantheon/README.md), we estimate that second and third episodes contributed 18.1 of the 23.2 fewer attacks per 100 people through the third attack at day 360. That is 78% of a different measure. A [check on raw counts](pantheon/COUNTS.md) cannot guarantee that a majority of the full-year difference came after the first attack. [Figure](pantheon/recurrence.png) · [Questions for the PANTHEON team](pantheon/share.md)

Of 968 randomized in the newer study, 924 entered the exacerbation analysis and 656 completed follow-up. [Table 1](https://www.nature.com/articles/s41467-024-51079-1/tables/1) includes 524 current, 244 former and 156 never smokers. Only 137 reported baseline COPD medication. The authors reported 40 vs 31 serious adverse events (P = 0.32) and 3 vs 5 deaths. The two trials cannot establish the benefit and harms of adding NAC to current maintenance therapy in people with smoking-related disease.

**What would change the decision?** Ask for recurrent-event follow-up by randomized arm and baseline history. In an independent trial with documented maintenance inhalers and adherence, prespecify total treated episodes and repeat episodes per randomized person by a common time, accounting for deaths and dropout. Include admissions, days unable to carry out ordinary activities, discontinuation and adverse events. Record smoking, cessation, mucus burden and lung function. Compare prior-history strata by interaction. Avoid selecting on a flare-up that happened after randomization. No lung repair claim follows.

## What did the model add?

**We cut the error in our first flare-up forecast by 17%.** That fixed a problem in how we trained ParticleGAN. We were still within 0.1% of using one curve for everyone. Treatment group alone could never give the 5% gain we were looking for in these records. [See the limit](CONDITIONAL.md)

![Five percent lower error was impossible with group alone. The best possible gain using these held answers was 0.46%.](../../../docs/first-attack-limit.svg)

### What went wrong in the first model?

ParticleGAN 0.18.0 with ALZ Unified v17 failed to improve first-event forecasts in three held groups. At 3,000 steps the average censoring-weighted Brier error was **0.2487** versus **0.2074** with observed arm curves and **0.2073** pooling both arms. The excess over arm curves was 0.0413 (paired interval 0.0295–0.0530). The model had allocation, time and event indicators in training. No individual predictors were available.

Both final seeds in one fold generated event coordinates entirely below the fixed 0.5 cutoff. All half-size fits produced zero estimated risk. In two post hoc checks, using fractional event mass lowered the full-size error to 0.2145 and matching the training event fraction gave 0.2214. Neither beat the simple curves. Use the trial measurements for this question. [Learning curves](brier.csv) · [Forecasts](forecasts.csv) · [Threshold diagnostics](decoder.csv) · [Alternative rules](diagnostic_brier.csv)

[Reproduce and check assumptions](REPLAY.md) · [Other mucus treatments](../human_use/README.md) · [COPD decisions](../README.md)
