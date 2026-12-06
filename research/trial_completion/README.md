# Do patients finish single-inhaler triple therapy more often?

In INTREPID, 6.55 more people per 100 assigned to the single inhaler failed to finish their assigned regimen (95% CI +4.01 to +9.09), even as more people met the symptom-response threshold. Study follow-up was similar in the two groups. The results support checking symptoms and treatment continuation separately after a switch.

## What happened in the trials

The two blinded trials enrolled symptomatic current or former smokers with at least 10 pack-years. They compared once-daily fluticasone furoate/umeclidinium/vilanterol with twice-daily budesonide/formoterol plus once-daily tiotropium. Triple-dummy masking meant everyone handled multiple devices. Each trial required 80–120% run-in adherence on the reference regimen. Their follow-up experience may differ from usual care. [Blinded replicate trials](https://pmc.ncbi.nlm.nih.gov/articles/PMC7257245/) · [207608 flow](https://clinicaltrials.gov/study/NCT03478683?tab=results) · [207609 flow](https://clinicaltrials.gov/study/NCT03478696?tab=results)

INTREPID was open label and compared the once-daily single inhaler with clinician-selected multiple-inhaler triple regimens. At 24 weeks 1,498/1,545 versus 1,493/1,547 completed follow-up. Only 1,256 versus 1,359 finished on their assigned regimen, defined as attending the final visit while receiving the assigned components. One participant assigned to the single inhaler never started. Of those who started, 288/1,544 versus 188/1,547 stopped. Retaining all randomized participants gives 289 versus 188 who failed to complete treatment. In turn, 242 versus 134 finished follow-up without finishing the assigned regimen. This comparison did not measure actual doses taken at home. [INTREPID report, Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8181617/) · [Registered participant and treatment flow](https://clinicaltrials.gov/study/NCT03467425?tab=results)

An adverse event was the recorded reason for stopping assigned treatment in 112 versus 29 people, a difference of +5.37 per 100 (95% CI +3.94 to +6.89). Lack of efficacy accounted for 56 versus 28 discontinuations, a difference of +1.81 per 100 (+0.67 to +3.00). Adverse events led to study exit in nine people in each arm. The paper reported excess treatment discontinuation in the single-inhaler group during the first eight weeks. Different drugs, open-label switching and prior device experience limit attribution to device count. [Reason-specific differences](disposition_effects.csv) · [INTREPID trial report](https://pmc.ncbi.nlm.nih.gov/articles/PMC8181617/)

The prespecified adjusted odds ratio for a response on the COPD Assessment Test, a decrease of at least two points, was 1.31 (95% CI 1.13 to 1.51) in favor of the single regimen. Documented responders numbered 731/1,539 versus 616/1,543 among those with required baseline covariates. The primary analysis used its registered rules for treatment changes and missing scores. [Registered CAT analysis](https://clinicaltrials.gov/study/NCT03467425?tab=results) · [Earlier comparison of symptoms and lung function](../regimen_delivery/README.md)

The table counts people. Differences are single minus multiple per 100 participants with pointwise Newcombe 95% intervals. Each person who left early has one primary exit reason.

| Trial | Outcome | Single | Multiple | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| 207608, 12 weeks | Left study early | 13/363 | 18/365 | −1.35 (−4.45 to +1.68) |
| 207608, 12 weeks | Adverse-event exit | 5/363 | 3/365 | +0.56 (−1.20 to +2.44) |
| 207608, 12 weeks | Other exit | 8/363 | 15/365 | −1.91 (−4.68 to +0.72) |
| 207609, 12 weeks | Left study early | 17/366 | 12/366 | +1.37 (−1.56 to +4.38) |
| 207609, 12 weeks | Adverse-event exit | 1/366 | 5/366 | −1.09 (−2.90 to +0.39) |
| 207609, 12 weeks | Other exit | 16/366 | 7/366 | +2.46 (−0.13 to +5.25) |
| INTREPID, 24 weeks | Left study early | 47/1545 | 54/1547 | −0.45 (−1.73 to +0.82) |
| INTREPID, 24 weeks | Adverse-event exit | 9/1545 | 9/1547 | +0.00 (−0.59 to +0.59) |
| INTREPID, 24 weeks | Other exit | 38/1545 | 45/1547 | −0.45 (−1.62 to +0.71) |

## Can the model predict a difference in completion?

We fitted the same conditional generator to two representations of the published source counts. One training row describes one outcome. In the second representation a row holds the fractions who completed the study, exited for an adverse event or exited for another reason in a group of 16. Circular windows through four permutations give each source participant the same weight. These overlapping windows add no new participants. Each generated row is projected onto the set of three nonnegative probabilities summing to one. The soft readout averages those probabilities. The hard readout counts which category is largest on each draw. [Protocol fixed before fitting](PROTOCOL.md) · [Source counts](source.csv)

All forecasts used only the source trial. The two empirical comparators estimate a probability for each class from the observed participants, either within each arm or pooling the arms. Each uses a half-count per class. The primary comparison required lower external error in the between-arm difference in all-cause exit and a paired 95% interval entirely below zero for the change in three-category log loss against all three specified comparators. We gave the two arms equal weight in the loss. The intervals condition on the frozen forecasts and the participants in each external trial. Trial selection and previously reported observations make this a retrospective test. [Frozen probabilities](forecasts.csv) · [All paired intervals](comparisons.csv)

The external study here is 207609, 12 weeks. The observed difference was +1.37 exits per 100. Lower error and log loss indicate better forecasts.

| Source-only prediction | Predicted difference per 100 | External difference error, points | External log loss |
|---|---:|---:|---:|
| Group of 16, soft | +0.0002 | 1.3660 | 0.19402 |
| Individual, hard | +0.0000 | 1.3661 | 0.38457 |
| Individual, soft | +0.0233 | 1.3428 | 0.26566 |
| Observed source arms | −1.3433 | 2.7094 | 0.19432 |
| Pooled source | +0.0000 | 1.3661 | 0.18752 |

The grouped model missed the prespecified comparison. Its change in log loss relative to observed source-arm frequencies was -0.00029 (paired 95% CI -0.00886 to +0.00827). Averaged across source arms, classes and the two seeds, the absolute source probability error was 1.13 percentage points for grouped soft predictions and 2.84 for individual hard classifications. Primary and alternative transport settings gave the same forecasts in this experiment. [Source diagnostics](source_diagnostics.csv) · [External scores](scores.csv)

Applied without recalibration at 24 weeks, the 12-week grouped forecast had log loss 0.16475 for INTREPID study follow-up. The pooled source rule achieved 0.16152. This model was trained on study exits. INTREPID’s assigned-treatment exits are assessed directly from its separate disposition record.

## Why the earlier binary model gave equal event counts

In the earlier treatment-delivery analysis, changing the arm label moved continuous scores but never changed the binary event classification in 32,768 matched pairs. Here we compared the midpoint’s distance from zero with half the shift induced by changing the label. Even the smallest excess of distance over half-shift across all pairs was 0.497 on the model score scale. A linear soft readout clipped to [0, 1] predicted a +0.10 per 100 difference for CAT response, against a source difference of +2.12 and a replication difference of +0.00. The older hard readout predicted zero. [Earlier analysis](../regimen_delivery/README.md) · [Distances to threshold](prior_margins.csv) · [All binary readouts](prior_scores.csv)

## Reproduce

Eight source fits use ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. Each fit runs 3,000 updates, with matched draws from two arms and 4,096 draws per arm. The seeds are 22 and 251. Receipts contain source and input hashes, model versions, learning curves at three training durations, and draw diagnostics. [Shared study environment](../clinical_response_replication/README.md) · [Formulation](../patient_outcomes/formulation.json) · [Fitted weights and receipts](fits)

```sh
python research/verify_formulation.py --check-pypi
python research/trial_completion/test_model.py
python research/trial_completion/analyze.py freeze
python research/trial_completion/analyze.py score
python research/trial_completion/prior_readout.py
python research/trial_completion/disposition.py
```

Refit the grouped primary model at seed 22 with `python research/trial_completion/model.py group16 primary 22`.
