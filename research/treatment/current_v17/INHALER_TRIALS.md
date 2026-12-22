# What happened when a steroid was added to COPD treatment?

**The three larger trials found fewer treated flare-ups.** Pneumonia was more common. One-year fracture counts were similar in ETHOS, while longer-term risk in people with osteoporosis remains unclear. The comparisons below use different measurements. They cannot rank the three medicines by net benefit.

[Back to our result](INHALER_BONE.md) · [Trial records](inhaler_bone/trials.csv) · [All source links](inhaler_sources.json)

## How often did people have flare-ups?

The trials kept the other inhaler ingredients the same between arms. Each enrolled current and former smokers with at least ten pack-years of exposure. These are **attacks requiring treatment or hospitalization**, expressed per 100 patient-years. Devices, doses, lung function and prior attacks differ across studies. Only contrasts within a row are randomized.

| Inhaled steroid and trial | With vs without steroid | Rate ratio and 95% interval | Severe attacks alone, rate ratio |
| --- | --- | --- | --- |
| Budesonide 320 µg, [ETHOS](https://www.nejm.org/doi/10.1056/NEJMoa1916046), 1 year | 108 vs 142 | 0.76 (0.69 to 0.83) | 0.84 (0.69 to 1.03) |
| Budesonide 160 µg, same control | 107 vs 142 | 0.75 (0.69 to 0.83) | 0.88 (0.72 to 1.08) |
| Fluticasone furoate 100 µg, [IMPACT](https://www.nejm.org/doi/10.1056/NEJMoa1713901), 1 year | 91 vs 121 | 0.75 (0.70 to 0.81) | 0.66 (0.56 to 0.78) |
| Fluticasone propionate 500 µg, [TORCH](https://www.cebm.net/wp-content/uploads/2016/09/Final-TORCH-study.pdf), 3 years | 85 vs 97 | 0.88 (0.81 to 0.95) | 1.02 (0.87 to 1.20) |

The amounts are per administration. ETHOS used glycopyrrolate and formoterol twice daily, IMPACT used umeclidinium and vilanterol once daily, and TORCH used salmeterol twice daily. Flare-ups were the primary outcome in ETHOS and IMPACT. TORCH primarily tested survival against placebo. We compared the combination to salmeterol. [Raw rates and analysis populations](inhaler_bone/rates.csv).

**Why 34 fewer attacks does not mean 34 more people avoided one.** In ETHOS, 48.0% on the 320 combination and 49.8% on the two other ingredients had at least one treated attack. That corresponds to 1.8 fewer people per 100, with an approximate 95% interval from 4.8 fewer to 1.2 more. Repeated episodes and follow-up matter. In IMPACT, 47.2% versus 50.0% had any attack and 10.8% versus 13.1% had a severe one. These figures use the [published participant counts](https://pmc.ncbi.nlm.nih.gov/articles/PMC8086537/), which differ slightly from the rate denominators in the registry.

**Switching strength.** The direct [320 versus 160 comparison](inhaler_bone/strength.csv) in ETHOS gave a rate ratio of 1.00 (0.91 to 1.10). This cannot establish that they work equally well or that one is safer. Reported fractures were 2.15% versus 1.79% and confirmed pneumonia 4.20% versus 3.53%. Both differences had intervals crossing zero. The trial did not compare hip scans by strength.

**Other outcomes matter.** In [ETHOS](https://pmc.ncbi.nlm.nih.gov/articles/PMC7924571/) 30 versus 56 deaths contributed to the final one-year analysis on and off treatment for 320 versus the nonsteroid arm (hazard ratio 0.51, 0.33 to 0.80). The 160 comparison included 44 deaths versus the same 56 (0.78, 0.53 to 1.16). Between strengths the estimate was 0.66 (0.41 to 1.05). [IMPACT](https://academic.oup.com/ajrccm/article/201/12/1508/8496657) reported 98 versus 66 deaths in groups of different sizes (0.72, 0.53 to 0.99). These analyses recovered follow-up and were secondary, with nominal intervals. In TORCH 193/1,533 versus 205/1,521 died (0.93, 0.77 to 1.13). The main TORCH survival comparison with placebo also fell short of its significance criterion.

## How big was the bone signal?

We set a research flag at **0.5 percentage points of additional hip density loss per year**. This was a way to decide what to check. It has no meaning as an individual clinical cutoff. More negative numbers below mean more loss with the steroid.

| Steroid and comparison | Hip density change with vs without | Difference used for the flag | Spine result |
| --- | --- | --- | --- |
| Budesonide plus glycopyrrolate and formoterol vs the latter two | −0.87% vs −0.32% at 52 weeks | **−0.55** points (−1.30 to +0.21) | −0.47 points (−1.38 to +0.45) |
| Fluticasone furoate plus vilanterol vs vilanterol | −0.27% vs +0.18% per year | **−0.46** (−0.97 to +0.06) | −0.51 per year (−1.11 to +0.10) |
| Fluticasone propionate plus salmeterol vs salmeterol | −2.9% vs −1.8% after 3 years | **−0.37** per year from the last visit | +1.9% vs +0.3% at 3 years |

Budesonide cleared our cutoff by **0.05 points**. Moving it to 0.6 would have flagged none. At 0.45 we would have flagged two. All three adjusted hip estimates allow no extra loss. The studies used different populations and methods. This cannot rank the drugs by safety. [See the scans and analysis types](inhaler_bone/density.csv) · [Try other cutoffs](inhaler_bone/hip_cutpoints.csv).

* **Budesonide.** The [KRONOS extension](https://pmc.ncbi.nlm.nih.gov/articles/PMC6664772/#Tab2) studied 320 µg twice daily. The main bone test was at the spine. The lower confidence limit stayed within the trial’s two-point margin. Hip density was secondary. The hip analysis included 128 and 119 people. At entry 101/194 and 95/174 were current smokers, with median smoking histories of 45 and 50 pack-years. The trial included post-bronchodilator lung function from 25% to below 80% of predicted and excluded severe osteoporosis or a baseline T-score below −2.5. The extension and [original study](https://clinicaltrials.gov/study/NCT02497001) overlap. We do not count them twice.
* **Fluticasone furoate.** The [three-year trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC7798365/) tested 100 µg once daily in moderate COPD. It met its primary hip margin of one percentage point per year. Only 19 participants started with a total hip T-score at or below −2.5. The [registry](https://clinicaltrials.gov/study/NCT01957150?tab=results) gives 130 and 132 for the hip slope. The article’s Table 2 lists the overall counts in the opposite order. At week 156 just 75 and 76 had scans, with hip changes of −1.29% and −0.16%. The reported slope uses more observations and unrounded values.
* **Fluticasone propionate.** The [smaller bone trial](https://clinicaltrials.gov/study/NCT00355342?tab=results) tested 250 µg twice daily. Its primary site was the spine. There were 39 current smokers in each group of 92 and 94 people. Only 57 and 51 contributed the final hip values. We divided the 1.10-point gap by three for screening only. The separate adjusted annual slope comparison was −0.30 (−0.78 to +0.24). The higher 500 µg strength in [TORCH](https://www.cebm.net/wp-content/uploads/2016/09/Final-TORCH-study.pdf) gave −3.2% versus −1.7% at the hip after about three years, among only 82/165 and 78/166 people with paired scans. It cannot replace the planned comparison.

## Did more people have fractures?

| Study | With steroid | Without | What was counted |
| --- | ---: | ---: | --- |
| [ETHOS 320](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=35) | 46/2,144 | 44/2,125 | People with any reported bone fracture in a year |
| ETHOS 160 | 38/2,124 | Same control | Same category |
| [Furoate and vilanterol](https://pmc.ncbi.nlm.nih.gov/articles/PMC7798365/) | 4/141 | 2/142 | People with fractures classified as nontraumatic on treatment |
| [Propionate and salmeterol](https://clinicaltrials.gov/study/NCT00355342?tab=results) | 6/92 | 3/94 | People reporting fractures except broken teeth, study report Table 22 |
| TORCH | 6.3% | 5.1% | Estimated three-year chance of a fracture. For nontraumatic fractures it was 1.7% vs 2.5% |

For ETHOS 320 the difference was **0.07 more people per 100**, with an approximate 95% interval from **0.80 fewer to 0.95 more**. The safety report does not isolate fragility fractures. [EUROSCOP](https://pubmed.ncbi.nlm.nih.gov/12108857/) reported new vertebral fractures in five budesonide recipients versus three on placebo among 653 people with paired spine films, with no clear between-group difference. The populations and inhalers differ.

In [IMPACT](https://portal.dimdi.de/data/ctr/O-2710122-3-0-3231F8-20200728161430.pdf) 98/4,151 versus 37/2,070 people had an event in a combined category of decreased density or associated fractures. Counting these as 98 and 37 fractures would be wrong. For [serious reports](inhaler_bone/reports.csv), the same person can be listed under two terms. We show [bounds on how many people](inhaler_bone/bounds.csv) by comparing the largest single count with the sum. For example, the upper bound for serious fractures on ETHOS 320 was 19, while Table S10 counted 46 people with fractures of any severity.

**Pneumonia was the clearer one-year difference.** Confirmed pneumonia in ETHOS 320 occurred in 90/2,144 versus 48/2,125, or 1.94 more people per 100 (0.88 to 3.02 more). IMPACT reported 317/4,151 versus 97/2,070, or 2.95 more (1.69 to 4.14). TORCH estimated 19.6% versus 13.3% over three years. Definitions differ. These numbers cannot be subtracted from attack rates to give a net benefit.

The [product information, section 5.13](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/212122Orig1s009lbl.pdf#page=10) discusses bone density. Broader [trial reviews](https://pubmed.ncbi.nlm.nih.gov/37592316/) [differ in their conclusions](https://pmc.ncbi.nlm.nih.gov/articles/PMC10676258/). A modest long-term risk remains possible. A useful comparison would track prior fractures, baseline density, smoking and cessation, falls, cumulative steroid exposure including tablets, mobility and deaths in the same people. Our result does not justify starting, switching or stopping medication.

## Did longer follow-up settle the bone question?

**No. Only half of the people randomized had both spine X-rays.** In [EUROSCOP](https://www.nejm.org/doi/full/10.1056/NEJM199906243402503), smokers with mild COPD took inhaled budesonide alone, 400 micrograms twice daily, or placebo for three years. This was a different population and treatment from ETHOS. Lung function changed early. The rate of decline from nine months onward was similar between groups.

| What we could verify | Budesonide | Placebo |
| --- | ---: | ---: |
| [Assigned at random](https://pmc.ncbi.nlm.nih.gov/articles/PMC10042218/) | 634 | 643 |
| Finished the study | 458 | 454 |
| [Had both spine X-rays](https://publications.ersnet.org/content/erj/19/6/1058) | 322 | 331 |
| Already had a fracture among those with both images | 43 | 38 |
| People with a new spine fracture | 5 of 322 | 3 of 331 |
| No paired X-rays | 312 | 312 |

We estimate **0.65 more people per 100**, with a 95% interval from 1.29 fewer to 2.76 more in the people with paired X-rays. The radiologists required at least 20% and 4 mm of lost height in a vertebra. The original article mentions eight new fractures on budesonide. The [dedicated analysis](https://pubmed.ncbi.nlm.nih.gov/12108857/) explicitly counts five **people**. We used that count and left the discrepancy visible.

**How easily could the direction change?** If no one missing either X-ray had a new fracture, the difference across everyone assigned would be 0.32 more per 100. If three of the 312 without paired images on placebo had a new fracture and none of the 312 on budesonide did, it would be 0.14 fewer. These are examples of what the missing data allow. The trial cannot tell us which scenario happened.

This result cannot answer whether adding a steroid to two inhalers increases hip fractures in people with severe COPD or established osteoporosis. We would need a comparison in that population with fracture follow-up even after people stop treatment.

[Source counts](completion/euroscop.csv) · [Missing-data scenarios](completion/scenarios.csv) · [All 313 possible budesonide counts](completion/tipping.csv) · [Calculation](completion_bone.py)
