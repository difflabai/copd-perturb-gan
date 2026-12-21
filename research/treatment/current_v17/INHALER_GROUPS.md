# What happens when we compare people with similar blood counts?

**Higher blood eosinophil counts went with larger reductions in flare-ups in both trials.** These are published subgroup results. We calculated how far apart the groups were and checked which conclusions depended on the assumptions. We have no model-based test for an individual.

[Back to our result](INHALER_BONE.md) · [Study plan](INHALER_GROUPS_PLAN.md) · [Clinical outcomes](INHALER_TRIALS.md)

## What happened to people with different blood counts?

In each row below, the only drug added to the comparison inhaler was the steroid. In [IMPACT](https://pubmed.ncbi.nlm.nih.gov/31281061/), people in the highest group averaged **1.03 attacks a year with the steroid and 1.83 without it**. That works out to 80 fewer attacks per 100 people followed for a year. The lowest group had 0.83 versus 0.94, a difference of 11. The same person could have more than one attack.

| Trial and treatment | Lower count | Middle count | Higher count |
| --- | --- | --- | --- |
| [ETHOS](https://pmc.ncbi.nlm.nih.gov/articles/PMC9738173/), budesonide 320 µg | 3% higher, unclear | 22% lower | 52% lower |
| Same study, 160 µg | 6% lower, unclear | 22% lower | 51% lower |
| [IMPACT](https://pubmed.ncbi.nlm.nih.gov/31281061/), fluticasone furoate | 12% lower, unclear | Different grouping | 44% lower |

These are relative differences in moderate or severe attack rates. The ETHOS bands were below 100, 100 to 299 and 300 or more cells per microliter. The outer IMPACT groups were below 90 and at least 310. Their [published intervals](inhaler_groups/effects.csv) include no benefit in all three low-count comparisons. This pattern does not specify a treatment cutoff. In IMPACT the average relative benefit was larger in former than current smokers. Both studies enrolled people with a history of attacks. This cannot predict treatment for an individual or for someone with infrequent attacks.

**Our check across the two trials.** We divided the rate ratio for higher counts by the one for lower counts. A value below one favors a larger relative reduction at higher counts. For ETHOS 320 it was **0.47** (approximate 95% interval 0.33 to 0.66), for ETHOS 160 **0.52** (0.37 to 0.74) and for IMPACT **0.64** (0.50 to 0.81). These contrasts use rounded log intervals and assume independent estimates. We also allowed every correlation from −1 to +1, checking the extremes and three intermediate values. Even the widest upper estimates were below one. Both strengths share a comparator. This is a check of known subgroup results without a correction for many comparisons. [See the calculations](inhaler_groups/contrasts.csv).

* **Daily activity and symptoms.** Lower scores on the St George’s Respiratory Questionnaire mean better health. In ETHOS, the 320 comparison averaged 4.47 points better in the highest band and 1.18 worse in the lowest over 24 weeks. In IMPACT the difference at 52 weeks was 2.78 points better in the highest group and 0.01 better in the lowest. These are differences between group means. They cannot tell us the share who noticed a benefit.
* **Pneumonia.** In ETHOS the 320 comparison had 18 confirmed cases among 382 versus 7 among 348 people in the low band, 59/1,452 versus 31/1,481 in the middle, and 13/310 versus 10/295 in the highest. We [recovered denominators](inhaler_groups/pneumonia.csv) by requiring agreement with every applicable rounded percentage and the published totals in [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9738173/). One control participant lacked a group. The case totals still match. There were too few cases to establish who is at greater risk. IMPACT also found no clear difference in how pneumonia varied with the count between arms.
* **How the whole inhaler compares.** In a [matched cohort of 20,388 pairs](https://www.bmj.com/content/387/bmj-2024-080409), people starting the budesonide triple inhaler had a higher rate of a first flare-up than people starting the furoate triple inhaler (hazard ratio 1.09, 1.04 to 1.14). For hospital admission with pneumonia the ratio was 1.00 (0.91 to 1.10). Treatment selection, frequency, device and both other ingredients differed. That comparison [cannot isolate the steroid](inhaler_groups/other_inhaler.csv).
