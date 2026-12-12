# A question for a pulmonary rehabilitation trial group

**Would the walking and symptom difference persist if both groups trained for the same time?** This is the most useful clinical follow-up from our COPD comparisons. It is a secondary analysis of a published trial, suitable for a replication request.

![More participants in the group assigned extra exercise crossed both thresholds. The average added change on each measure fell below its individual benchmark.](walk.png)

![Eleven people in the extra program versus two controls also improved at least three points on Dyspnoea-12. Only one did so at six points.](breath.png)

## Short message for a potential collaborator, unsent

We reanalyzed [a randomized comparison in older adults with stable COPD](https://doi.org/10.1371/journal.pone.0349597). Both groups did whole-body breathing exercises. The group assigned an additional active cycle of breathing techniques also had 30 more minutes of training per day.

At three months, 17 of 25 people in the extra training group walked at least 25 metres farther in six minutes and lowered their COPD Assessment Test score by at least two points. Four of 26 controls did both. Counting all seven dropouts against the extra training group still gives 17 of 29 versus 7 of 29. The adjusted average differences were smaller than the individual thresholds, 19.5 metres and 1.0 point.

We previously [reported the same counts at 30 metres](https://github.com/difflabai/copd-perturb-gan/pull/56) for these participants. We chose the 25-metre analysis after seeing the paper. At a stricter three-point CAT threshold the counts were 6/25 and 1/26. Requiring three points of improvement on Dyspnoea-12 alongside the original walking and CAT thresholds gave 11/25 versus 2/26. Requiring six points gave 1/25 versus 0/26.

We would like to clarify the baseline lung measurements. The workbook lacks smoking histories. Our baseline models did not reliably improve walking forecasts by allowing treatment effects to vary across people.

Is there an independent, time-matched comparison with both outcomes, measured adherence, adverse events and follow-up after supervised training ends? We would particularly value a replication in people with documented smoking-related COPD, including current and former smokers.

[Reproducible analysis](README.md) · [Underlying data](https://doi.org/10.1371/journal.pone.0349597.s001)

## Separate question for the source team, unsent

Dear Dr. Chan and colleagues,

Thank you for making your data available. We reproduced both 6MWD means before and after training and the adjusted 19.54 m advantage. We noticed two details that affect which patients the results describe.

1. The eligibility criteria give a post-bronchodilator FEV1/FVC below 70%. In S1, six of 25 experimental and five of 26 control baseline ratios are at least 70%. Were these obtained at a different visit or under different conditions from the diagnostic measurement?
2. We find a mean of 64.81 in the control sheet’s single FEV1% column. Table 1 reports 66.14. Does that column represent baseline, and are separate pre and post values available?

We also want to describe completion accurately. We inferred 29 assigned to each arm from the reported four and three withdrawals. Is that correct? If there are aggregate data on attendance, smoking exposure, exacerbations or other adverse events by arm, could you point us to them? No identifying information is needed.

## Separate question for the inspiratory training team, unsent

Dear Dr. Tounsi and colleagues,

Thank you for publishing the paired measurements from [your trial](https://doi.org/10.1371/journal.pone.0257595). We reproduced the experimental group’s mean pre and post six-minute walk distances. For those same 16 people we found a mean change of 42.25 m with a sample SD of 17.13 m. The change column in [the data](https://doi.org/10.6084/m9.figshare.16606721) agrees with subtracting each starting value. Table 3 gives 42.6 ± 25.4 m. Could you confirm which values to use for the walking changes, and whether the last comparison in Table 3 is between post-training levels or between changes?

Thank you for helping us interpret the size and variability of the effect.
