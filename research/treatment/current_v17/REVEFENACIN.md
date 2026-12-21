# Does revefenacin help people feel better?

**About 11 more people per 100 assessed reported a meaningful improvement with revefenacin than with placebo.** This compares the strength sold in the US over 12 weeks. The difference favored the drug in three trials. Roughly one person in four lacked a response result. If those people did much worse on the drug and much better on placebo, the advantage could disappear.

![At day 85 the differences per 100 assessed were 15.1, 6.4 and 12.5. Two intervals include zero. Combined, 11.2 more people improved, with an approximate interval from 4.3 to 18.1.](../../../docs/revefenacin.svg)

**What we’d pursue.** Use this existing treatment as a check on future search methods. For the treatment question, ask whether people who need a nebulizer do better than on another suitable long-acting inhaled medicine, following everyone even if they stop. These placebo comparisons cannot answer that. They also give no evidence of lung repair or a reason to change an individual’s treatment.

## What our search added

Our [first ranking with ParticleGAN and CellGemma](EVERYDAY.md) put revefenacin **second of 25**. Measured tissue put it third. [Reading two positions](SECOND_GENE.md) dropped it to fifth and [decoding full answers](FULL_DECODER.md) to 13th. That instability and the original third place with measured tissue leave little basis for crediting ParticleGAN with a better choice. [All six ranks](revefenacin/rank.csv) · [Current release check](RELEASE.md)

Our fixed ranking test used the first eligible trial arm, **88 micrograms**. The [US nebulizer solution](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6dfebf04-7c90-436a-9b16-750d3c1ee0a6) is **175 micrograms**. We found day-85 counts for that arm in both trials and in a third trial in China that we had previously compared on a mean score. We matched the same question across all three. This [follow-up plan](REVEFENACIN_PLAN.md) acknowledges which results were already known. It adds no points to the old leaderboard.

## Who improved at the marketed strength?

A response was a fall of at least four points on the St George’s Respiratory Questionnaire, which asks how breathing problems affect symptoms, activity and daily life. Airflow was the primary outcome. The table compares people with a recorded questionnaire result within each blinded randomized trial.

| Trial | Improved on revefenacin | Improved on placebo | Extra per 100 assessed (95% interval) |
|---|---:|---:|---:|
| [0126](https://clinicaltrials.gov/study/NCT02459080?tab=results) | 68/139 | 46/136 | +15.1 (+3.5 to +26.2) |
| [0127](https://clinicaltrials.gov/study/NCT02512510?tab=results) | 67/149 | 54/140 | +6.4 (−4.9 to +17.5) |
| [China](https://clinicaltrials.gov/study/NCT05046795?tab=results) | 58/110 | 45/112 | +12.5 (−0.5 to +25.1) |

We averaged the three differences, weighting by people listed as starting either arm in each trial (407, 406 and 257). The estimate of **+11.2** met our [rule for an encouraging signal](revefenacin/decision.json). Equal trial weights gave +11.3. Leaving out each trial in turn gave +8.8 to +14.1. The lower limit for the main estimate was +4.3, short of our five-person target. A more conservative interval covering all six arm rates together allowed **−12.1 to +33.6**. Neither interval covers bias from who gets assessed or from choosing this drug after seeing results. [All estimates](revefenacin/summaries.csv)

**The original tests matter.** These are our unadjusted differences. The [US statistical review, Table 8](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=28) reports odds ratios near 2.1 and 1.3 for 175 versus placebo, with p values of 0.8045 and 0.7346 after accounting for multiple tests. Neither trial cleared that bar on this outcome. The China registry reports a logistic regression odds ratio of 2.10 (1.16 to 3.84, p = 0.0144). The registry doesn’t specify the covariates here. The raw counts give an odds ratio of 1.66. Its mean score and responder results describe the same trial.

## How much do the missing results matter?

We have 193 responses among 398 assessed on the drug and 145 among 388 on placebo. Results were missing for **126 of 524** on the drug and **158 of 546** on placebo. There were fewer assessments than completions in the first two trials. Counting discontinuations alone would miss that.

| Assumption about the 284 missing results | Extra responses per 100 starters |
|---|---:|
| Count only documented improvement | +10.1 (approximate 95% interval +4.6 to +15.7) |
| Both missing groups have the same response rate, anywhere from 0% to 100% | +5.4 to +10.1 |
| Drug group 10 percentage points worse and placebo group 10 points better than those assessed in their own arm | +5.9 |
| Shift each by 21.1 percentage points in those directions | About zero |
| Allow any answers | −18.7 to +34.3 |

These are separate assumptions. For another way to read the [tipping points](revefenacin/limits.csv), if a quarter of unassessed drug recipients improved, improvement among about 56% of unassessed placebo recipients would erase the advantage. This example uses constant missing-group rates across trials. We cannot tell which assumption holds. [Missing by trial](revefenacin/unknowns.csv)

**Does 175 beat 88?** The two direct comparisons went opposite ways. Against 70/148 and 67/145 at 88, the differences were +1.6 and −1.2 per 100 assessed. Combined, **+0.2** (−7.9 to +8.3). This cannot establish superiority or equivalence on daily life. [Trial calculations](revefenacin/differences.csv)

## Who was studied and what about harm?

Participants were at least 40, had moderate to very severe COPD and had smoked at least ten pack-years. The trials included current and former smokers. China required former smokers to have quit for over six months. All compared once-daily nebulized treatment with placebo. The [first two trials](https://pubmed.ncbi.nlm.nih.gov/30974049/) used a PARI LC Sprint jet nebulizer. The first trial screened out people whose airflow responded to placebo. In 0126 and 0127, 79/198 and 74/197 in the 175 arms and 72/209 and 73/208 on placebo used a long-acting beta agonist with or without an inhaled steroid. In China, 87/129 and 87/128 used a long-acting beta agonist. These differences limit generalization. We cannot isolate benefit after smoking cessation. [Eligibility and efficacy review](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000SumR.pdf#page=13)

| Trial | Stopped before completing, drug vs placebo | Serious events, drug vs placebo | Deaths, drug vs placebo |
|---|---|---|---|
| 0126 | 40/198 vs 58/209 | 10/198 vs 14/209 | 0/198 vs 1/209 |
| 0127 | 35/197 vs 52/209 | 5/197 vs 7/209 | 1/197 vs 0/209 |
| China | 22/129 vs 29/128 | 14/129 vs 11/128 | 1/129 vs 0/128 |

The registry counts people. Follow-up ran through day 85 in 0126 and 0127 and up to 30 days after the last dose in China. Serious event differences went both ways. All intervals span zero and meaningful harm remains possible. We kept the windows separate. We cannot identify who improved without harm. [Safety by arm](revefenacin/safety.csv) · [Counts, dates and group IDs](revefenacin/arms.csv)

## Check the denominators

* In 0127 two sites with suspected misconduct were excluded. The [statistical review](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=17) describes 645 randomized across all strengths and placebo, 34 excluded and one placebo participant never treated. The registry lists 611 starters, 610 at baseline and 209 on placebo for safety compared with 208 at baseline. We kept the source denominator for each outcome. Counting 208 instead barely changes the estimate. Adding 11 and 13 unknown outcomes at 175 and placebo from differences in the [airflow sets in Table 17](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=45) leaves +5.5 in the opposing ten-point scenario. These are hypothetical missing outcomes. [Alternative sets](revefenacin/sites.csv)
* China reports 258 randomized and 257 in the two groups after one randomized in error. No outcome was assigned to that extra person.
* We used Newcombe intervals for individual differences. The combined interval uses independent binomial variances and fixed weights. The conservative calculation takes a Clopper–Pearson limit for each tail of each arm, dividing 0.05 among 12 tails. All are conditional on the observed denominators and apply to this mix of trials only.

## Reproduce our comparison

Run in this directory with the [project environment](README.md). The first check uses the archived extraction. To verify against the [source hashes](revefenacin/inputs.csv), put the original files under their listed names in a folder and also run `python revefenacin_inputs.py /path/to/files --check`.

```sh
python revefenacin_inputs.py --check
python revefenacin.py --check
python -m unittest test_revefenacin
```
