# What did the wider search tell us about COPD?

**We found 21 more medicines with a comparison involving breathing or lung function. None of those 21 established a new benefit for people with smoking-related COPD.** The one extra study directly in that population tested salmeterol, which already had four comparisons. We would move warfarin down the list for new COPD experiments.

We read the titles of the measurements in 40,812 randomized trials with published results across all conditions. We checked the groups to see whether an existing medicine was the only treatment assigned differently. We counted comparisons in **any** population, including relevant side effects. The lab results stay unchanged. No new comparison here is a reason to start or stop a medicine.

| Medicines | Earlier search | First comparison here | Either search |
| --- | ---: | ---: | ---: |
| 360 with missing lab data | 14 | +21 | 35 |
| All 529 | 15 | +42 | 57 |

[Find a medicine and see who was studied](https://difflabai.github.io/copd-perturb-gan/trials.html) · [Earlier results](../direct_trials/README.md) · [Plan](PLAN.md) · [Audit and replay](REPLAY.md)

## Which experiments would we change?

**Set warfarin aside for lung repurposing.** This was one of four medicines from our 53 proposed lab follow-ups with extra patient data. In people with worsening idiopathic pulmonary fibrosis who had no other reason to take warfarin, 14 of 72 died on warfarin and 3 of 73 on placebo. The trial stopped early. It cannot tell us the risk in COPD or what someone using an anticoagulant for a separate medical reason should do. [Trial](https://clinicaltrials.gov/study/NCT00957242?tab=results) · [Publication](https://pubmed.ncbi.nlm.nih.gov/22561965/)

**Keep sirolimus as a comparison for research.** In another lung disease, lymphangioleiomyomatosis, the rate of change in the volume exhaled in one second averaged +1 mL/month in 46 people assigned sirolimus and −12 in 43 on placebo over a year. The effect faded after treatment stopped. Serious events occurred in 23 and 18 people respectively. This provides an example of slowing loss while on treatment. It cannot establish repair or an effect on smoking damage. The other two follow-ups had comparisons in [pulmonary fibrosis](https://clinicaltrials.gov/study/NCT02688647?tab=results) and [systemic sclerosis](https://clinicaltrials.gov/study/NCT03919799?tab=results) for belumosudil and [tuberculosis](https://clinicaltrials.gov/study/NCT04575519?tab=results) for ibuprofen. [Sirolimus trial](https://clinicaltrials.gov/study/NCT00414648?tab=results) · [MILES](https://doi.org/10.1056/NEJMoa1100391)

**Keep the direct evidence in front.** We recovered a small [safety study](https://clinicaltrials.gov/study/NCT00372112?tab=results) by reading the treatment groups. It enrolled 68 people with COPD across four groups. The study required a smoking history of more than ten pack-years. The salmeterol group included 10 current and 8 former smokers. Placebo included 7 and 10 respectively. At day 14 the adjusted difference in airflow 22–24 hours after dosing was +96 mL, with a 95% interval from −69 to +260 mL. Only 13 and 17 contributed to that reading. One salmeterol participant had a serious heart rhythm event, versus none with placebo. This secondary measure was too imprecise and brief to resolve longer-term loss. [Sponsor record](https://www.gsk-studyregister.com/trials/B2C108562) · [Summary](https://filehosting-v2.pharmacm.com/api/Attachment/Download?tenantId=80217381&parentIdentifier=B2C108562&attachmentIdentifier=035809a5-2a85-4341-a262-a2ebb83069a4&fileName=20538.pdf) · [Report](https://filehosting-v2.pharmacm.com/api/Attachment/Download?tenantId=80217381&parentIdentifier=B2C108562&attachmentIdentifier=66809183-b759-4890-b9d4-7db1b302373e&fileName=gsk-b2c108562-clinical-study-report-redact.pdf)

## Why counting safety reports fails

We matched five trials from our initial review to their own safety tables. The results describe two different things. A person may have several flare-ups, and the safety report may use a different term or omit them. **Use the dedicated flare-up outcome.** In [RE²SPOND](https://clinicaltrials.gov/study/NCT01443845?tab=results), the specific serious COPD label appeared for 0 of 1,178 people on roflumilast and 3 of 1,174 on placebo. Yet the study recorded **0.28 and 0.29 severe flare-ups per person per year**. Overall, 180 and 162 people had a serious event. Neither the zero nor the 0.28 means the same thing as a percentage of people.

| Trial | Moderate or severe attacks per person per year, drug vs placebo | Rate ratio and 95% interval | People with the exact serious COPD term |
| --- | --- | --- | --- |
| [RE²SPOND](https://pubmed.ncbi.nlm.nih.gov/27585384/) | 1.17 vs 1.27 | 0.92 (0.81–1.04) | 0/1,178 vs 3/1,174 |
| [REACT](https://pubmed.ncbi.nlm.nih.gov/25684586/) | 0.805 vs 0.927 | 0.868 (0.753–1.002) | 144/968 vs 184/967 |

Both studies followed people with severe COPD and frequent attacks for a year. The primary intervals included no difference. For severe attacks alone the ratios were 0.95 (0.75–1.19) and 0.757 (0.601–0.952) respectively. REACT also reported a different model for its main outcome. These studies had different participants and background care. We did not pool them or choose the more favorable model. [All five comparisons](control_rates.csv) · [Earlier roflumilast trials](https://pubmed.ncbi.nlm.nih.gov/19716960/) · [Glycopyrronium trial](https://pubmed.ncbi.nlm.nih.gov/22151296/)

The safety and analysis populations can differ even within one trial. Preserve the separate denominators. The [full audit](REPLAY.md) also explains why we set aside the tuberculosis lung-volume estimate and one [salmeterol measurement](https://clinicaltrials.gov/study/NCT01181895?tab=results) with 1,116 reported for a group of 116.

## Did this help compare predictions?

Neither full-length ParticleGAN top ten gained an outcome comparison here. Both cell-based CellGemma lists picked up **ambrisentan**. In idiopathic pulmonary fibrosis, disease progression was more frequent with ambrisentan than placebo, 90/329 versus 28/163. That is a warning to investigate, never a COPD efficacy signal. [Trial](https://clinicaltrials.gov/study/NCT00768300?tab=results) · [Publication](https://pubmed.ncbi.nlm.nih.gov/23648946/)

These are the [previously saved lists](../../rounds/2026-12-15-products/picks.json). We did not retrain the models on patient data. Neither the comparisons nor the safety terms count toward a lab pass. [All 33 lists](coverage.csv) · [Medicine and trial IDs](medicines.csv)

## What did we miss?

Of the 65 earlier comparisons, the simpler name search found 41, adding aliases found 55 and checking treatment groups found 62. Requiring a posted title on our list left 55. We retained all earlier comparisons. Search terms can miss code names, measures embedded in text and studies with different designs. Public trial data can be incomplete. [Known comparisons](known.csv)

* The new title review covered [571 links](review.csv) between 105 medicines and 416 trials with 1,262 matching titles. We could isolate one ingredient for 137 links in 129 trials, covering 52 medicines. 26 medicines had at least one primary measure. 30 of the 52 still lack lab data. Some medicines had different studies in the earlier search.
* For serious events we reviewed [172 links](event_review.csv) for 90 medicines in 130 large masked trials. In 77 trials, covering 45 medicines, we could identify the right groups. Only 31 trials covering 21 medicines had a relevant term with explicit counts in both groups. [All groups including absent terms](event_pairs.csv)

The same people can appear under several outcomes, arms or terms. We never added them across rows. Selection was frozen before the new downloads. The reviews and checks for errors came afterwards. This exploratory work may contain errors and misses. [ClinicalTrials.gov terms](https://clinicaltrials.gov/terms-conditions) · [Source checks and limitations](REPLAY.md)
