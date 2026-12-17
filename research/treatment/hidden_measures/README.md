# What did the extra trials tell us about COPD?

**We found trial results for 45 of 359 medicines missing lab data, up from 40.** The five additions were tested for other conditions. Another nine medicines had results for individual symptoms or less comparable groups. None gives us a new reason to try a drug for smoking-related COPD.

The methotrexate group walked 24.5 metres farther than at the start. The placebo group improved by 21.3 metres. The small difference could go either way. [See the trial](https://clinicaltrials.gov/study/NCT00759811?tab=results).

![Methotrexate vs placebo. Six-minute walk after 12 weeks. The 95% confidence interval includes no difference.](../../../docs/recovered.svg)

We also recovered lung function results for glycopyrronium, already used in COPD. Five clearly labelled comparisons showed more air exhaled in one second than with placebo. They shared a control group.

[Find a medicine](https://difflabai.github.io/copd-perturb-gan/trials.html#find) · [Check the intervals](intervals.csv) · [Download the comparisons](studies.csv)

## What changed for COPD?

* **We found two more comparisons for a medicine already used in COPD.** The [day 28 table for glycopyrronium](https://clinicaltrials.gov/study/NCT01119950?tab=results) was outside the primary dose model. The groups exhaled 51, 100, 86, 72, 116, 142 and 225 mL more than placebo in one second. These are differences of posted means. Two dose descriptions conflict with the group titles, so we set aside the first two for any dose comparison. The others share the same placebo group. The trial had 388 randomized participants and overlapping groups. The [authors’ model](https://pubmed.ncbi.nlm.nih.gov/23217058/) gives smaller estimates at the high end. We do not use the raw numbers to choose a dose.
* **A second study measured how much air people could breathe in.** The [first day of a crossover study](https://clinicaltrials.gov/study/NCT01699685?tab=results) shows 2.94 versus 2.87 litres with and without glycopyrronium added to indacaterol. With 38 in each group, the difference of 70 mL has a wide range from 292 mL less to 432 mL more. The [full paired analysis](https://pubmed.ncbi.nlm.nih.gov/28077140/) reported 76 mL more, with a range from 10 mL less to 161 mL more. These are two views of the same people.
* **A treatment withdrawal answers a different question.** In the [fluticasone study](https://clinicaltrials.gov/study/NCT00975195?tab=results) the estimated walking difference after a year was 3.53 m in favour of continuing, with a range from 2.69 m less to 9.74 m more. We reversed the published comparison to show continued treatment first. A separate [iloprost study](https://clinicaltrials.gov/study/NCT01437878?tab=results) had two assigned participants and no usable outcome. We kept the missing result.

### What about the five additions?

Amiodarone, carvedilol, ezetimibe, methotrexate and tamoxifen now have a first result among the medicines missing lab data. **All five were tested in other diseases.** In the [heart failure trial](https://pubmed.ncbi.nlm.nih.gov/19944358/) shown above, 23 and 24 finished. We used the posted group sizes of 25 each. The range depends on the study’s handling of missing results.

* The repeat ParticleGAN search and its measured version both chose tamoxifen. In [pulmonary arterial hypertension](https://clinicaltrials.gov/study/NCT03528902?tab=results), eight people per group walked 377.9 versus 405.5 m after 24 weeks. The difference was −27.6 m, with an approximate range from −166.3 to +111.1 m.
* Both versions of the CellGemma cell profile search picked famotidine. The [adjusted walking changes](https://clinicaltrials.gov/study/NCT03554291?tab=results) in pulmonary arterial hypertension were −17.0 and +4.7 m. The difference of −21.7 m is descriptive. Famotidine already fell short on the lab screen.

Neither result establishes how a drug would affect breathing, lung damage or everyday activity after smoking. See the [earlier smoking-related trials](../paired_trials/README.md).

## Can we tell which search worked better?

**No.** Looking inside tables added observations. Both full ParticleGAN searches gained as many comparisons as the same searches using measured cell data in place of generated data. A count measures how much we can check, even when a result goes against the drug.

| Medicines with a comparison in people, any condition | [Earlier](../paired_trials/README.md) | After checking tables | Including narrower results |
|---|---:|---:|---:|
| All 529 | 67 | 77 | 92 |
| 359 missing lab data | 40 | 45 | 54 |
| ParticleGAN · first ten | 1 | 1 | 1 |
| Measured version · first ten | 1 | 1 | 1 |
| ParticleGAN · repeat ten | 1 | 2 | 3 |
| Measured version · repeat ten | 1 | 2 | 3 |

We checked 580 treatment comparisons across 457 outcomes in 241 trials. We retained 196 medicine and trial combinations from 186 trials, including separate results for narrower questions. Of these trials, 79 contributed a medicine comparison missing from the earlier trial list. **No medicine got its first comparison in the disease we are targeting.** Reusing a trial adds no new participants.

The main count requires a separate result for a relevant test. The last column also allows narrower results such as single questionnaire items and groups that might include children. Neither count includes safety reports alone. Neither tells us how many medicines helped. These results leave the original lab decisions unchanged.

[Check all 33 lists](coverage.csv) · [All medicines](medicines.csv) · [How to reproduce this](REPLAY.md) · [Back to the treatment question](../../../README.md)
