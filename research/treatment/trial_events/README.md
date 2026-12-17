# Did losartan help prevent serious COPD flare-ups?

**Losartan is worth another look for serious flare-ups.** Two trials reported fewer people with one on losartan. The larger trial leaves room for no benefit and found no slowing of emphysema. We wouldn’t change treatment on this evidence.

![People with a serious COPD flare-up. Pilot, 7 of 54 on losartan versus 18 of 52 on placebo. Larger trial, 6 of 108 versus 15 of 112. The larger trial’s interval includes no difference.](../../../docs/trial-events.svg)

[Find a medicine](lookup.csv) · [All group counts](results.csv) · [Check the method](REPLAY.md)

## How many people had a serious flare-up?

| Trial | Losartan | Placebo | Difference in percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| [Pilot · 1 year](https://clinicaltrials.gov/study/NCT00720226?tab=results) | 7 of 54 | 18 of 52 | −21.7 (−36.7 to −5.4) |
| [Larger trial · up to 48 weeks](https://clinicaltrials.gov/study/NCT02696564?tab=results) | 6 of 108 | 15 of 112 | −7.8 (−15.9 to +0.1) |

A negative difference means a smaller share of people reported the event on the drug. An interval that includes zero leaves room for no difference. We chose the examples after seeing the reports. These intervals describe individual comparisons among many, so a striking result could be a chance finding.

## Why the counts differ in the larger trial

The [LEEP registry](https://clinicaltrials.gov/study/NCT02696564?tab=results) lists **6 of 108 versus 15 of 112** under serious events. A separate line for severe flare-ups lists **7 of 108 versus 14 of 112**. The [trial report, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9799269/#tbl3) counts **7 of 106 versus 15 of 112** with a flare-up requiring hospitalization. These are overlapping views of one study. The public summaries do not explain every difference.

The trial report counted 7 hospital episodes on losartan and 21 on placebo. Some people had more than one. The published rate ratio was 0.36, with a 95% interval of 0.02 to 6.51. That leaves substantial uncertainty. The rates of moderate flare-ups were similar. [A different COPD trial](../other_trials/README.md#why-counting-safety-reports-fails) shows how much a safety label can miss.

Both studies enrolled people who currently or previously smoked. The pilot listed 100 mg daily. LEEP started lower and aimed for the same daily amount. Low blood pressure kept 11 people assigned losartan and six assigned placebo from moving to the higher dose. The larger study found [no slowing of emphysema on scans](../direct_trials/README.md). We’d check for fewer hospitalizations in an independent population with similar COPD severity and smoking history before treating the flare-up result as reliable.

## What did we gain for COPD?

**We could compare overall serious events for 167 of 359 medicines with incomplete lab results.** That includes 128 without an earlier direct clinical measure in this project. 186 have neither a direct measure in that search nor an overall serious event comparison in this one.

| Among the 359 | Medicines |
|---|---:|
| At least one comparison for any serious event | 167 |
| With an observation period reported | 144 |
| With a clear window of at least 24 weeks and 100 people per group | 10 |
| With a COPD, emphysema or flare-up report | 36 |
| With that report and a related condition in the registry | 4 |

Of the 36, 33 had a serious event report and 9 had another event report. Some had both. Applying the same event dictionary to the [earlier pairs](../other_trials/event_pairs.csv) gives 13 medicines. This search adds 24. We retain one earlier medicine that this search missed. **37 medicines have a relevant event comparison across the two searches.** The two searches used different study designs and reporting rules.

The five medicines with overall serious event totals and a matching condition label include four with a selected event. Confirm smoking history and severity separately. Unlisted events remain unknown. These data cannot establish that the drug caused an event or prevented one.

## Did it help with the [planned lab tests](../active_parent/README.md)?

For bosutinib, methotrexate and riluzole we found overall serious event totals, all in other conditions. Riluzole was on a ParticleGAN list. None of its five comparisons measured serious COPD flare-ups here. Losartan was outside all 33 top tens. It still has just one usable lab level.

We kept the original drug lists and lab results unchanged. A placebo comparison of reported events cannot replace a gene measurement or establish a new clinical use. [Coverage by list](coverage.csv) · [All accepted studies](cohort.csv) · [The original question](https://difflabai.github.io/copd-perturb-gan/#trial-events)
