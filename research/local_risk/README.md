# Can background pneumothorax rates guide endobronchial valve decisions?

Among selected former smokers with severe homogeneous emphysema, marked hyperinflation and little or no collateral target-lobe ventilation, IMPACT found better six-month function after Zephyr valves. Mean differences versus standard care were **28.3 m farther on the six-minute walk and 7.51 points better on the St George’s Respiratory Questionnaire (SGRQ)**. Ten of 43 valve recipients and none of 50 controls had a pneumothorax in the FDA’s 30-day treatment period. That definition includes events after subsequent bronchoscopies within the specified post-procedure window. Standard-care patients could cross over after six months, limiting the randomized comparison to that time. [IMPACT trial and response definitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC8743904/) · [FDA safety table 6](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002C.pdf#page=23)

**Who gained function without early pneumothorax?** IMPACT reports how many improved and how many had a pneumothorax. The cross-tabulation linking the two outcomes in individual people is unavailable. The table below allows every possible overlap with the ten early pneumothoraces and either response status for participants omitted from an endpoint. Counts are uniquely recoverable from the published one-decimal percentages and outcome-specific denominators. The trial used last observation carried forward where available. These bounds apply to its reported response definition.

| Six-month response | Responders/assessed, valves | Responders/assessed, control | Possible responders without early pneumothorax, valves vs control | Possible difference per 1,000 randomized |
|---|---:|---:|---:|---:|
| SGRQ improved ≥4 points | 23/36 | 15/48 | 13–30/43 vs 15–17/50 | −38 to +398 |
| Walk improved ≥26 m | 19/42 | 11/50 | 9–20/43 vs 11/50 | −11 to +245 |
| FEV₁ improved ≥100 mL | 13/43 | 4/50 | 3–13/43 vs 4/50 | −10 to +222 |

The margins establish average functional improvement and a substantial early procedural risk. Each range for the combined outcome spans zero. These are identification bounds in the randomized sample. Sampling uncertainty would add further uncertainty. In discussions of valves, the expected walking gain and the need for experienced post-procedure pneumothorax management both matter. [Responder and harm margins](response_margins.csv) · [Exact bounds](clinical_bounds.csv) · [FDA instructions](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002C.pdf#page=6)

## Does knowing the local control risk improve the forecast?

TRANSFORM, LIBERATE and IMPACT each observed zero control pneumothoraces. Their sample sizes still give different smoothed control risks. In the matched 45-day test, calibrating the model by odds lowered its prediction from 28.5% to 17.4%, against 29.7% observed. Adding the empirical risk difference to the local baseline predicted 28.5%. The ratio estimate is highly sensitive to smoothing when both comparator counts are zero. IMPACT’s procedure-related 30-day window is a descriptive horizon and phenotype sensitivity. The model comparison uses the primary ALZ formulation with separate source-arm fits. All percentages in the forecast columns refer to the treated arm.

| Evaluation | Control observed | Treated observed | Original model | Model with local control | Empirical odds ratio with local control | Empirical risk difference with local control |
|---|---:|---:|---:|---:|---:|---:|
| LIBERATE | 0/62 | 38/128 (29.7%) | 28.5% | 17.4% | 16.8% | 28.5% |
| IMPACT | 0/50 | 10/43 (23.3%) | 28.5% | 20.6% | 20.0% | 28.7% |

The primary model did not establish an advantage over both prespecified references in LIBERATE. Its paired Brier difference was −0.001317 (95% bound −0.002229 to −0.000506) against the empirical odds-ratio forecast and 0.015032 (95% bound −0.002151 to 0.034357) against the original model. Lower Brier loss is better. These bounds condition on the published forecasts and local controls. [Scored forecasts](external_scores.csv) · [Paired loss bounds](paired_brier.csv) · [Decision](decision.json)

The empirical model gives a 95% predictive interval of **0 to 127 events among 128** in LIBERATE. It propagates source and control-arm sampling uncertainty under a common odds ratio, plus variation in the treated count. Differences in the true treatment effect across settings would introduce additional uncertainty. The local comparator outcomes come from the evaluation trial itself. Planning before enrollment requires an independent baseline estimate from a comparable population. [Predictive intervals](empirical_intervals.csv) · [Alternative control sources and denominators](local_controls.csv)

## Reproduce

The input probabilities come from the twelve previously trained ParticleGAN 0.16.2 checkpoints using the shared ALZ `unified_v17` configuration. This experiment freezes new predictions without refitting the generators. It uses reported source-arm denominators for smoothing. Neither synthetic draws nor repeated reports add clinical participants. The target publications were available when the protocol was written. [Frozen protocol](PROTOCOL.md) · [Checkpoint-backed source predictions](../arm_transport/forecasts.csv) · [ALZ formulation](../patient_outcomes/formulation.json) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, the integrated replay reconstructs the source forecasts from weights before recomputing seven analysis outputs. For an isolated run with those source forecasts present, execute `calibrate.py freeze`, `calibrate.py score` and `clinical.py` in `research/local_risk`.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```
