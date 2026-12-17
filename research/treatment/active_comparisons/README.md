# What did comparing treatments add for COPD?

**We recovered 24 COPD trials comparing treatments.** Seven medicines from our search appeared. None of the 11 medicines awaiting a lab test was among them.

We reopened trials that compared two active treatments. Our earlier search asked what changed when one drug was added. These studies ask which of two options worked better. Finding a comparison does not mean the medicine helped.

![24 studies matched the patient group, 34 involved other populations and 1 lacked a usable comparison. None of the 11 medicines awaiting tests appeared in the relevant trials.](../../../docs/active-comparisons.svg)

### Which comparisons matter to people?

**Fewer people went to hospital on tiotropium than on salmeterol in one trial.** Of 100 people like those in [POET-COPD](https://pubmed.ncbi.nlm.nih.gov/21428765/), about 7 on tiotropium and 9 on salmeterol had a flare requiring admission over a year. The raw difference was 2.1 fewer per 100, with an approximate 95% interval from 0.8 to 3.3 fewer. The [registered analysis](https://clinicaltrials.gov/study/NCT00563381?tab=results) reports a risk ratio of 0.77 (0.66 to 0.89). This is an existing comparison we recovered. It does not establish a new use for either inhaler.

| Outcome and time | First group | Other group | What we can say |
|---|---|---|---|
| [People admitted for a flare in 52 weeks](https://clinicaltrials.gov/study/NCT00563381?tab=results) | Tiotropium 262/3,707 | Salmeterol 336/3,669 | Secondary outcome. People had at least ten pack-years of smoking, moderate to very severe disease and a recent flare. |
| [A moderate or severe flare in 52 weeks](https://clinicaltrials.gov/study/NCT01119937?tab=results) | Glycopyrronium 24/123 | Tiotropium 9/40 | The interval spans 19 fewer to 10 more people per 100. This different outcome and comparator cannot confirm the admission result. |
| [Treatment failure within 90 days of a flare](https://clinicaltrials.gov/study/NCT00789997?tab=results) | Etanercept 16/40 | Prednisone 12/38 | About 8 more failures per 100 on etanercept. The interval spans 13 fewer to 28 more. |
| [Clinical cure after ten days](https://clinicaltrials.gov/study/NCT01658020?tab=results) | Zabofloxacin 86.71% of 143 | Moxifloxacin 86.26% of 131 | Only 274 of 342 people were in this analysis. Different treatment lengths. Similar percentages alone cannot establish equivalence. |

**Moxifloxacin** was the only medicine here with no earlier main comparison in any population. This short antibiotic study cannot answer whether it prevents future flares or preserves lung function. We kept a [chronic bronchitis study](https://clinicaltrials.gov/study/NCT00254566?tab=results) separate because it did not require confirmed COPD.

### Can people breathe more easily?

The [week 12 comparison](https://clinicaltrials.gov/study/NCT01985334?tab=results) reported an improvement in breathlessness of 2.30 points for glycopyrronium and 0.51 with a choice of short-acting inhalers. The comparison group could receive different drugs. In a [different trial](https://clinicaltrials.gov/study/NCT01613326?tab=results) against tiotropium, the corresponding scores were 1.99 and 2.18. A higher score means more improvement. These trials ask different questions. We cannot rank all three options using these numbers.

### Where the counts can mislead

* **People and periods.** Thirteen trials assigned separate groups. Eleven gave participants more than one treatment over time. [One](https://clinicaltrials.gov/study/NCT01691482?tab=results) put the two drug names in row headings under one column. The same people contribute both results. A [second](https://clinicaltrials.gov/study/NCT00674817?tab=results) required COPD and a smoking history despite its earlier population flag. Its background drug has conflicting units, so we kept the comparison within levels.
* **Who finished.** In POET-COPD, 3,122 and 3,021 finished. At least one serious event was reported for 545 of 3,707 and 606 of 3,669 respectively. Serious events may include admissions. Do not add these counts. The acute [etanercept study](https://pubmed.ncbi.nlm.nih.gov/23161645/) reported serious events in 4 of 41 versus 7 of 40 on prednisone. In the antibiotic trial neither group reported one. None of these counts establishes the cause of an event.
* **What changed.** Fourteen trials made a straightforward exchange of drugs. Others changed combinations, devices, order or background treatment. Fourteen of our 24 chosen outcomes measured airflow. Only the remaining ten measured symptoms, flares or clinical response. Twenty-two trials specified a smoking history. We did not estimate effects by current smoking or cessation.

### Did our searches gain a lead?

Both CellGemma lists picked docetaxel. Its five added comparisons measured symptoms in people with lung cancer. They do not settle the COPD question. The ParticleGAN lists received no new evidence of benefit in smoking-related COPD. Our [losartan follow-up question](../trial_events/README.md) remains separate.

## Did we fill a gap?

| What we counted | Number |
|---|---:|
| Previously set aside trials checked | 59 |
| Trials in the intended population | 24 |
| Trials with numbers in other populations | 34 |
| Trials we could not use | 1 |
| Medicines from our search in the 24 relevant trials | 7 |
| Medicines on our [missing-test list](../active_parent/plans.csv) in those trials | 0 of 11 |

Across **all populations**, 77 medicines had a [main comparison](../hidden_measures/medicines.csv) before this review. With the separate inventory of alternative treatments, we have a record for 89. Of the 12 additions, 1 came from the intended population and 11 only from elsewhere. Counting narrower domains in the earlier search leaves 8 additions. Of the original 12 additions, 5 lacked lab data. All 5 gained information only in other populations. None can fill a missing lab result or settle which search method performs best.

[All studies and exclusions](trials.csv) · [Find a medicine](medicines.csv) · [Treatment results](values.csv) · [Posted analyses](analyses.csv) · [Raw event differences](binary.csv) · [Who finished](flow.csv) · [Serious events](serious.csv) · [Selection plan](PLAN.md) · [Reproduce](REPLAY.md)

This is a retrospective check of public trials. It does not recommend changing treatment.
