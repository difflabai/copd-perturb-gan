# Why did we flag budesonide?

**Pneumonia was more common when budesonide was added.** That triggered a check in this project. Our flag carries no information about regulatory status.

**Budesonide still has the clearest daily-life result of the three drugs we picked.** In ETHOS, about eight more people per 100 reported a meaningful improvement [at one year](ETHOS_YEAR.md). We found no clear increase in people leaving because of an adverse event. Counting exits alone would have missed the pneumonia difference.

![People leaving after an adverse event per 100. We estimated 0.45 fewer with umeclidinium, 1.4 fewer with budesonide and 1.1 fewer with indacaterol. All three ranges include no difference.](../../../docs/completion.svg)

[Exact counts and intervals](completion/chart.csv) · [Our ranking of six drugs](COMPARATORS.md) · [Check all 103 trials](completion/review_queue.csv)

## What changed with budesonide?

[ETHOS](https://clinicaltrials.gov/study/NCT02465567?tab=results) compared the higher budesonide strength with the same two other ingredients, glycopyrronium and formoterol. Participants included current and former smokers with previous flare-ups. Each row below counts people. Different rows can include the same person.

| Outcome | With budesonide | Without | Difference per 100 (95% interval) |
| --- | ---: | ---: | --- |
| [Breathing and daily life improved by week 24](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=67) | 1,068/2,119 | 893/2,096 | +7.8 (+4.8 to +10.8) |
| [Breathing and daily life improved at week 52](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=28) | 937/2,119 | 766/2,096 | +7.7 (+4.7 to +10.6) |
| [Confirmed pneumonia over 52 weeks](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=32) | 90/2,144 | 48/2,125 | +1.94 (+0.88 to +3.02) |
| [Left because of an adverse event](https://clinicaltrials.gov/study/NCT02465567?tab=results) | 118/2,157 | 147/2,143 | −1.39 (−2.84 to +0.05) |
| [Did not finish for any reason](completion/outcomes.csv) | 449/2,157 | 563/2,143 | −5.46 (−7.98 to −2.92) |

Improvement meant a drop of at least four points on a lung health survey. Lack of benefit accounted for [103 versus 171 departures](completion/reasons.csv). Serious events overall affected 426/2,144 versus 433/2,125. A specific harm can increase even when the totals are close.

**What would change our decision?** Link improvement, pneumonia and time on treatment for the same people at the same visit. Separate current and former smokers and prior flare-ups. We checked [both outcomes at one year](ETHOS_YEAR.md), including time on treatment. We still need the overlap among the 937 and 766 people who improved. The [earlier comparison](INHALER_BENEFIT.md) covers 24 weeks. Our [separate bone model](INHALER_BONE.md) raised a different question. [One year of fractures](INHALER_TRIALS.md) looked similar. The longer study lacked paired X-rays for nearly half the participants.

## Did the other picks hold up?

* **Umeclidinium** added to fluticasone furoate and vilanterol improved the average survey score by [1.8 points at 52 weeks](https://clinicaltrials.gov/study/NCT02164513?tab=results). Exits for adverse events were 162/4,151 versus 180/4,134.
* **Indacaterol** added to glycopyrronium improved it by [2.07 points at 64 weeks](https://clinicaltrials.gov/study/NCT01120691?tab=results). Exits were 59/741 versus 67/741. We lack a comparable death count in this record.

Both average differences fell short of our four-point screen. All three picks had a secondary benefit signal and an upper limit below two extra exits per 100. At one extra exit, indacaterol becomes uncertain. **Choosing the largest trials or using compressed tissue produced the same three picks** as ParticleGAN with CellGemma. The results show no advantage over those shortcuts.

## Two other treatments worth checking

**Dupilumab.** Among people with frequent flare-ups and high blood eosinophils, [two trials](RESPONDERS.md) found 8.4 and 4.9 more survey responders per 100. Only the first difference clearly favored treatment. In [BOREAS](https://clinicaltrials.gov/study/NCT03930732?tab=results) 7/468 versus 9/471 left for adverse events. In [NOTUS](https://clinicaltrials.gov/study/NCT04456673?tab=results) it was 14/470 versus 7/465, or 1.47 more per 100 (−0.50 to +3.58). Deaths were 8/469 versus 9/470 and 14/469 versus 8/464. Our one-extra-death rule flagged NOTUS. Neither trial settles whether the drug caused a difference in deaths. [Stopping treatment](https://www.ncbi.nlm.nih.gov/books/NBK624199/table/tr8269868382087082_ch01_t14/?report=objectonly) and leaving a study were counted separately.

**Revefenacin.** We recovered [two missing comparisons](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=18) at 12 weeks. At the originally selected 88 micrograms, 22/212 versus 33/209 left because of adverse events in one trial and 28/205 versus 26/209 in the other. At [175 micrograms](REVEFENACIN.md) the counts were 23/198 and 20/197 against the same placebo groups. All four ranges include no difference. The shared groups cannot count as independent tests.

## Can we fill gaps with ParticleGAN?

**We should leave them open.** We found exit counts in 79 registry records and two more reports. Of the 81 comparisons, five had at least two extra exits per 100. Our earlier flags missed [AZD7624](https://clinicaltrials.gov/study/NCT02238483?tab=results), with 7/108 versus 3/105. The range is wide, from 2.55 fewer to 10.20 more per 100.

We gave ParticleGAN just the serious-event difference and withheld entire drug groups. In 59 trials it missed four of five large differences. Its average error was **1.66 people per 100**. Guessing no difference gave 1.64. In the two extra revefenacin comparisons it got both directions right but estimated −0.23 and +0.23 against −5.41 and +1.22 observed. We used only observed counts for decisions.

[All results and missed signals](COMPLETION_NUMBERS.md) · [Rules, sources and replay](COMPLETION_METHODS.md)
