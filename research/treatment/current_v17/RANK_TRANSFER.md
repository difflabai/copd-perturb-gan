# Did the new search find more drugs that make breathing easier?

**No. The search missed two of three promising results.** In this separate test of 25 drugs, ParticleGAN kept the same four picks. Of those four, only revefenacin passed our survey test. Picking the four largest trials found tiotropium and formoterol, the two we missed. Our second pick, tadalafil, raised a concern. Three of five deaths in its group happened before the first dose.

![ParticleGAN kept the starting order. Umeclidinium and aclidinium missed, tadalafil was unclear, and revefenacin was the one favorable pick. Tiotropium ranked fifth and formoterol last.](../../../docs/rank-transfer.svg)

We used Alzheimer’s and fracture trials to choose how to combine 16 scores from drug targets, tissue samples and Google’s CellGemma. Neither run found a rule that beat the starting average in training. **One signal, two misses and one unclear result** made the cut. Fourteen of 25 drugs still lack a clear comparison. This test looks at a breathing questionnaire in placebo trials, separately from the [combination inhaler search](COMPARATORS.md).

[A wider search](PREFERENCES.md) found no extra winners. Looking beyond the largest study uncovered five drugs with at least two favorable survey results.

## What did we miss?

* **Tiotropium ranked fifth.** Its 5 µg group had better health scores than placebo at week 24, by 3.45 points on a 100-point scale. The [trial report, figure 5](https://www.resmedjournal.com/article/S0954611113000541/pdf#page=7) resolves the comparison. That is below our four-point threshold for a larger average difference. The [next study](https://clinicaltrials.gov/study/NCT01610037?tab=results) used 18 µg and a different visit. We lack the matching test. [Eighteen of 427 vs 32 of 429](https://clinicaltrials.gov/study/NCT00528996?tab=results) left the first study for adverse events. Six of nine reviewed comparisons favored tiotropium, with three unresolved.
* **Formoterol ranked last.** We found the comparison for 9.6 µg alone among the results for combination inhalers. At 24 weeks the advantage was [4.70 points in one trial](https://portal.dimdi.de/data/ctr/O-2714416-1-0-F5AF41-20191212142754.pdf#page=9) and [1.06 in the next](https://portal.dimdi.de/data/ctr/O-2714416-1-0-60AF6C-20190731135645.pdf#page=12). Only the first passed. Both were secondary measures. In the first trial [14 of 483 vs 3 of 238](https://clinicaltrials.gov/study/NCT02343458?tab=results) left for adverse events. That difference is uncertain.

## What happened to our four picks?

| Pick | What people reported |
| --- | --- |
| 1. Umeclidinium | A [3.03-point advantage](https://clinicaltrials.gov/study/NCT02184611?tab=results) at day 168 fell short of the test. The add-on comparison at the top of our site asks a different question. |
| 2. Tadalafil | Only [16 vs 10 people](https://clinicaltrials.gov/study/NCT01862536?tab=results) contributed to the one-year scores. They also had pulmonary hypertension. Six-month changes within one group cannot fill the gap. |
| 3. Revefenacin | At 88 µg, [70 of 148 vs 46 of 136](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000SumR.pdf#page=18) reported a four-point improvement. This missed the trials’ stricter test and did not repeat clearly. See the [separate comparison at 175 µg](REVEFENACIN.md). |
| 4. Aclidinium | The [24-week result](https://pmc.ncbi.nlm.nih.gov/articles/PMC4273456/) for this ingredient alone was 0.71 points worse than placebo. Four of its other five comparisons passed. |

**Why check the deaths on tadalafil?** The registry lists 5 deaths among 23 vs 1 among 13. The [trial paper, table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9053004/) reports the same counts among 28 and 14 assigned. Three of the five died before a dose. The table even describes one death before randomization. These totals cannot tell us how much risk the drug caused. Three people assigned tadalafil and none assigned placebo withdrew for intolerance. Keep that separate from the registry, which omits a reason for leaving. [Both calculations and their uncertainty](rank_transfer/followup.csv)

## What would we change?

Recover exact trial comparisons before training on the rankings. The added sources changed the first-study count from **one signal to three**. Trial size went from zero to two without changing a pick. The best new ParticleGAN proposals also found two when we forced the search to use them. An untrained generator and a simple average of the best 24 starting rules each found two. None of the 14 drugs with a second eligible study passed both of the first two tests. This search gives us no new treatment lead.

---

The chart shows every new pick and every first-study signal. Start is the initial ranking. Search includes ParticleGAN’s proposals. A signal means one favorable comparison. A miss means it fell short of the statistical screen. None of these ranks is a treatment recommendation.

[How we tested the search](RANK_TRANSFER_METHODS.md) · [Every trial and warning](rank_transfer/trials.csv) · [New sources](rank_transfer/additional_sources.csv) · [All scores](rank_transfer/scores.csv)
