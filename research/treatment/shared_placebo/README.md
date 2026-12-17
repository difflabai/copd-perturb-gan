# What did two baricitinib doses tell us about risk?

**We found safety comparisons for five more medicines.** Baricitinib was on our list for lung cell tests. In a lupus trial, about 10 in 100 people at either dose had a serious event, compared with 5 in 100 on placebo.

![Baricitinib for lupus. People with a serious event, 5 of 105 on placebo, 11 of 105 at 2 mg and 10 of 104 at 4 mg.](../../../docs/shared-placebo.svg)

[Find all 529 medicines](medicines.csv) · [Compare the doses](results.csv) · [Check our work](REPLAY.md)

## How many people were affected?

A serious event affected 11 people at 2 mg and 10 at 4 mg. The two groups shared the same 105 people assigned placebo. We counted them once. A serious event can come from illness or treatment.

| Trial and outcome | Placebo | Lower dose | Higher dose |
|---|---:|---:|---:|
| [Lupus trial · up to 32 weeks](https://clinicaltrials.gov/study/NCT02708095?tab=results) | 5 of 105 | 11 of 105 at 2 mg | 10 of 104 at 4 mg |

The [24-week lupus trial](https://pubmed.ncbi.nlm.nih.gov/30043749/) reported the same counts. The registry window extends to 32 weeks. Two later lupus trials also had a higher fraction with serious events on each dose than on placebo, but the two dose groups changed order between trials. [First trial](https://pubmed.ncbi.nlm.nih.gov/36848918/) · [Second trial](https://pubmed.ncbi.nlm.nih.gov/36848919/). These studies provide context only. We did not combine them. A [separate small study](https://clinicaltrials.gov/study/NCT02758613?tab=results) in healthy participants recorded zero in all four groups, each with eight or nine people.

## What changes when we compare the amounts directly?

| Higher dose minus lower dose | Difference in percentage points | 95% interval | Allowing for all three comparisons |
|---|---:|---:|---:|
| 4 mg vs 2 mg | −0.9 | −9.4 to +7.6 | −11.4 to +9.7 |

The last column covers both doses against placebo and the higher dose against the lower one for the same outcome. An interval spanning zero leaves room for a difference in either direction. Each study has one placebo group. We used it once for the group count and left it out of the direct comparison of the two amounts.

We would keep the lung lab question separate. There are growth readings at two lower drug levels. We still need the gene readings and a test of airway function. These safety results cannot establish that baricitinib helps people breathe.

## Which gaps could we fill?

Of 359 medicines missing lab results, **43 had at least two drug amounts we could compare** for serious events in 81 trials. Alogliptin, baricitinib, deferiprone, loxapine and oxcarbazepine each gained an overall serious event comparison.

| Medicines with incomplete lab results | Earlier searches | Added here | Total |
|---|---:|---:|---:|
| Overall serious events vs placebo | 167 | 5 | 172 |
| Selected events related to the disease | 37 | 4 | 41 |

Cariprazine, estradiol, fingolimod and metoclopramide each gained a COPD, emphysema or flare-up report in this comparison. A report alone cannot show whether a medicine works. The second row includes the [older event pairs and two-group search](../trial_events/README.md). A medicine can appear in both rows.

Baricitinib is the only one of the 11 retained lab plans in this dose comparison. Two drugs on the first ParticleGAN lists had multiple groups here, lurasidone and telmisartan. Neither result tells us whether lung function improves.

These are group assignments from published research. They tell us neither how much active medicine reached the tissue nor what anyone should take. No lab result, prediction or missing value changed. [Study groups](arms.csv) · [Coverage](coverage.csv) · [Project report](https://difflabai.github.io/copd-perturb-gan/#shared-placebo)
