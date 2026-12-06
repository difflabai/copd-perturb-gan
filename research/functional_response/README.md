# Respiratory quality of life after chlorhexidine oral rinse

In the blinded CLIMB pilot of twice-daily 0.12% chlorhexidine oral rinse, **10/20 assessed chlorhexidine recipients and 5/20 placebo recipients** improved by at least four points on the St George’s Respiratory Questionnaire (SGRQ) over eight weeks. The difference was +25.0 percentage points (unadjusted 95% score interval −4.7 to +49.4). All four withdrawals were in the active arm. This patient-reported result supports a confirmatory trial with respiratory quality of life as its primary outcome. [CLIMB trial](https://doi.org/10.1136/bmjopen-2021-050271) · [Participant data](https://doi.org/10.5061/dryad.m0cfxpp37) · [FDA SGRQ responder threshold](https://www.fda.gov/media/71121/download)

| Eight-week observation | Chlorhexidine | Placebo |
| --- | ---: | ---: |
| Randomized participants | 24 | 20 |
| At least a four-point reduction in SGRQ among assessed participants | 10/20 (50%) | 5/20 (25%) |
| Mean SGRQ change | −4.68 | +1.70 |
| Mean breathlessness, cough and sputum diary score change | −0.33 (19 measured) | −0.11 (18 measured) |

Counting all four missing active outcomes as failures or as successes gives an observed-sample response difference of **+16.7 to +33.3 points**. Combining those possibilities with sampling uncertainty gives a wider range, **−11.2 to +55.4 points**. The trial reports that one person withdrew before using the study product and three were lost to follow-up. SGRQ was secondary. The trial’s primary biological endpoint did not improve. [Randomized flow and outcomes](https://pmc.ncbi.nlm.nih.gov/articles/PMC8672026/) · [Response counts and calculations](outcomes.json)

All participants had a smoking history. Median exposure was 50 pack-years in each arm, and 6/24 active and 7/20 placebo participants were current smokers. At eight weeks there were mouth-irritation reports from 0/18 active and 1/19 placebo participants with a recorded answer. The small safety sample leaves uncommon harms unresolved. Effects on future exacerbations, durable daily activity and lung repair remain unestablished. [Clinical records and safety denominators](outcomes.json) · [Published trial](https://doi.org/10.1136/bmjopen-2021-050271)

## Predicting response in the intervention arms

We fit each rule on participants who had both a baseline and a follow-up measurement in the comparator arm. We then used baseline measurements to forecast response in each intervention arm. Each participant contributed once to the Brier score, the average squared difference between predicted probability and observed response. Lower scores are better. [Protocol](PROTOCOL.md) · [Baseline groups and fitted probabilities](rules.csv)

| Intervention | Method | Participants scored | Observed response | Predicted response | Brier score |
| --- | --- | ---: | ---: | ---: | ---: |
| Chlorhexidine | Overall comparator frequency | 20 | 50.0% | 25.0% | 0.312 |
| Chlorhexidine | Comparator frequency by baseline group | 20 | 50.0% | 28.0% | 0.320 |
| Chlorhexidine | Unified v17 primary | 20 | 50.0% | 21.7% | 0.330 |
| Chlorhexidine | Unified v17 challenger | 20 | 50.0% | 22.7% | 0.325 |

The overall placebo response frequency had the lowest Brier score. All four methods underpredicted the observed response in the chlorhexidine arm. This small pilot supplies a reason to test the quality-of-life outcome in a larger trial. It gives no reliable basis for selecting recipients using the model. [Held-out scores](scores.csv)

## Reproduce the analysis

From the repository root, install the pinned study environment and replay the saved models and aggregate results. The replay downloads checksummed public records into a local cache.

```bash
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

To repeat the training for one saved fit, run `python -B research/functional_response/model.py fit primary 22`. Both variants use ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, seeds 22 and 251, and 3,000 updates. The saved fits record the comparator data digest, learning curve and forecast. Individual trial outcomes stay in the local source cache. [Shared formulation](../patient_outcomes/formulation.json) · [Saved fits](fits/)
