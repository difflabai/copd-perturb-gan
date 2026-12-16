# Did the extra trials turn up a new use for a medicine in COPD?

**Neither naloxone nor ketoconazole eased breathlessness in these short COPD tests.** People rated breathing as harder with naloxone. Ketoconazole made almost no difference.

![Neither eased breathlessness. Naloxone 83 and Saline 77 for intensity in 14 people. Ketoconazole 72.5 and Placebo 72.6 for unpleasantness in 20 people. People rated two different aspects of breathlessness from 0 to 100. Higher is worse. Each person tried both treatments.](../../../docs/trial-check.svg)

[Explore the results](https://difflabai.github.io/copd-perturb-gan/trials.html) · [Trial groups](pairs.csv) · [How to check the numbers](REPLAY.md)

## Did we find more comparisons?

**Yes. We went from 35 to 40 of the 359 medicines with missing lab data.** Five additional medicines had a first comparison. Only naloxone and ketoconazole were tested in people with smoking-related COPD. These comparisons can change which questions we pursue. The missing lab measurements remain missing.

We searched **7,958 additional randomized trials**. The earlier [parallel trial search](../other_trials/README.md) missed studies in which people switched treatments, studies with more than one assignment and even some ordinary trials with the wrong design label. We checked the actual groups, then compared results for the same outcome with and without a single drug.

| Medicines | Earlier comparisons | First comparison here | Total with comparisons |
| --- | ---: | ---: | ---: |
| 359 with missing lab data | 35 | +5 | 40 |
| All 529 | 57 | +10 | 67 |
| 97 on at least one top ten | 12 | +1 | 13 |

85 additional trials provided comparable summaries for 28 medicines. **30 trials involving 11 medicines studied people with COPD.** Of these, 25 trials for 10 medicines explicitly mentioned smoking exposure in the eligibility criteria. We kept the other five separate. We count a medicine once even if several trials studied it. These are counts of available evidence across different populations and outcomes. They cannot establish benefit or guide someone’s treatment.

## Two drugs we can move down the list

* **Naloxone.** Fourteen people with COPD and smoking exposure tried saline and naloxone on separate days. During breathing against resistance they rated intensity **83 with naloxone and 77 with saline** out of 100. Higher was worse. The [paper](https://doi.org/10.3109/15412555.2011.560132) reports an interval of 2.69 to 9.38 points higher. The [registry analysis](https://clinicaltrials.gov/study/NCT00958919?tab=results) lists a difference of 5 despite rounded means differing by 6. It describes 154 repeated ratings per treatment. We cannot verify participant-level uncertainty from those ratings. Treat this as a short-term warning against pursuing it for relief of breathlessness.
* **Ketoconazole.** Twenty people with COPD rated discomfort during the same kind of challenge. The scores were **72.5 with drug and 72.6 with placebo**. The [study team](https://pubmed.ncbi.nlm.nih.gov/23715032/) found similar ratings and endurance. The [registry](https://clinicaltrials.gov/study/NCT01378520?tab=results) shows 20 people per treatment and only 10 per safety group. Neither study recorded a serious event in those tables. A brief challenge gives little information about chronic treatment.

Both studies required at least 10 pack-years of smoking. Each person received both treatments. We kept the 14 and 20 people as the sample sizes, regardless of how often they rated symptoms. Even assuming the strongest possible positive correlation between each person’s two ratings, a simple interval for ketoconazole still crosses zero at the reported precision. [Sensitivity analysis](uncertainty.csv)

## Did the search find real benefits too?

Yes. **These were already COPD treatments.** In [108 people with moderate to severe COPD](https://pubmed.ncbi.nlm.nih.gov/22973092/), glycopyrronium improved cycling endurance by 21% after three weeks. The [adjusted group times](https://clinicaltrials.gov/study/NCT01154127?tab=results) were about 506 and 417 seconds. Ninety-five people completed the study. The trial included current and former smokers and used a 14-day break between treatments. One serious event was reported among 102 exposed to drug, none among 102 exposed to placebo.

[Adding budesonide to formoterol](https://pubmed.ncbi.nlm.nih.gov/20692140/) increased cycling time by an estimated **69 seconds** after one week. Simply subtracting [posted means](https://clinicaltrials.gov/study/NCT00489853?tab=results) gives 88 seconds, with 96 and 98 contributing. We use the investigators’ analysis. Smoking history was unclear from the registry criteria. Neither result establishes slower lung damage.

## Other leads we checked

| Medicine | What changes |
| --- | --- |
| Metformin | [Fourteen enrolled](https://clinicaltrials.gov/study/NCT03651895?tab=results), all with more than 15 pack-years. Only three completed both treatments. The one-month symptom scores of 16.6 and 13.2 are medians from eight exposures each. They do not estimate the same people’s improvement. The [preprint](https://www.medrxiv.org/content/10.1101/2024.11.13.24317228v1.full) reports eight withdrawals for lower respiratory infections. Too incomplete to settle the question. |
| Sildenafil | Among [ten people with COPD and emphysema without pulmonary hypertension](https://pubmed.ncbi.nlm.nih.gov/22360383/), six-minute walking distance differed by −7.8 metres (95% interval −23.2 to +7.5). Side effects were more frequent. This weighs against advancing it for this group. |
| Ivacaftor | The [two-week pilot](https://clinicaltrials.gov/study/NCT02135432?tab=results) had eight on drug and four on placebo. A [longer study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12091003/) found no clear breathing or mucus clearance advantage. |
| Roflumilast | A [small study in former smokers](https://pubmed.ncbi.nlm.nih.gov/30964381/) found no clear improvement in mucus clearance over a month. That is a different question from preventing flare-ups. |

## What did the models add?

ParticleGAN picked telmisartan. Using measured data instead of generated data picked it too. The extra walking test involved people with narrowed leg arteries. It tells us nothing specific about smoking-related COPD. In the [leg artery trial](https://clinicaltrials.gov/study/NCT02593110?tab=results), even the comparison within the exercise group had an interval that included no difference (−24.41 metres, 95% interval −54.59 to +5.78). Neither CellGemma cell-based list nor the repeat ParticleGAN run gained a first comparison. None of the 11 retained lab proposals had a new comparison.

We compared the same [33 saved lists](../../rounds/2026-12-15-products/picks.json), including both ParticleGAN 0.18.1 runs and the rules using measured data in their place. We did not fit to these outcomes. None of the lists gained a first comparison in the target patients. More trial coverage cannot show a model win when lists choose the same medicines or tests measure different things.

[All medicine IDs](medicines.csv) · [Every list](coverage.csv) · [Which lab tests remain?](../active_parent/README.md) · [Plan](PLAN.md)
