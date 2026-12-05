# What can the six-week home rehabilitation records establish?

A conflict between the published treatment allocation and the data dictionary reverses which program appears to improve daily function. Baseline measurements help predict the recorded endpoint, but prediction accuracy cannot identify the treatment received. Independent randomized evidence supports offering structured home rehabilitation when center access is difficult.

## Which group received live supervision?

The author’s SPSS file contains 60 unique participants, 30 per group, with complete baseline and six-week function scores. Its group label reads “1 = control, 2 = experimental”. The accompanying published protocol identifies **group 1 as supervised tele-rehabilitation and group 2 as unsupervised home rehabilitation**. Both groups were to exercise for six weeks. The protocol specifies the timed Londrina ADL task circuit. Finishing faster favors the participant. The released ADL fields have no unit label. The protocol lists registry identifier CTRI/2025/09/095364. [Data and dictionary](https://doi.org/10.17632/xxfn9py9s8.1) · [Vatsa et al., published protocol](https://www.jcdr.net/article_fulltext.asp?id=24038)

| Source group | Baseline task score | Six-week score | Change |
| --- | ---: | ---: | ---: |
| 1 (file label “control”) | 17.27 | 15.42 | −1.86 |
| 2 (file label “experimental”) | 19.29 | 21.72 | +2.42 |

Under the protocol mapping, supervised minus unsupervised change is **−4.28 recorded time units** (approximate 95% CI −5.02 to −3.54). Assigning supervision to the file’s experimental group gives **+4.28** (+3.54 to +5.02). Group 1 also gained 9.17 points on the balance field while group 2 lost 4.60. The other outcomes cannot resolve the allocation key. The assignment log or an authoritative data-dictionary correction is needed before using this comparison to choose supervision. [Outcome and orientation audit](scores.json)

The protocol required an FEV₁/FVC ratio below 0.7 and FEV₁ above 50%, and excluded active smokers and people who had stopped within three months. Fourteen baseline ratio entries exceed 100, and eight baseline FEV₁ entries are at most 50. The deposit does not specify spirometry units well enough to reconstruct eligibility, individual smoking history, or cumulative exposure. It also lacks adverse-event and hospitalization fields. The six-week score cannot quantify an effect on exacerbations, durable independence or lung repair. [Source file](https://doi.org/10.17632/xxfn9py9s8.1) · [Eligibility and outcomes](https://www.jcdr.net/article_fulltext.asp?id=24038)

## What the independent trials support

In a separate 120-person randomized trial, the two-year rates of hospitalization or emergency presentation were 1.18 events per person-year with telerehabilitation, 1.14 with unsupervised home training and 1.88 with control care. Both structured home approaches reduced acute-care use compared with control in that trial. The comparison does not establish a general advantage for live supervision. [Zanaboni et al.](https://doi.org/10.1164/rccm.202204-0643OC)

Another trial randomized 166 people with COPD to center-based rehabilitation or a home program with one home visit and weekly telephone support. At completion the difference in six-minute walking distance favored home care by 18.6 m (95% CI −3.3 to 40.7), meeting the prespecified noninferiority criterion. Gains were poorly maintained at 12 months. These data support a home option for people with limited access to a center and distinguish short-term exercise capacity from long-term maintenance. [Holland et al.](https://doi.org/10.1136/thoraxjnl-2016-208514)

## Prediction and treatment-effect precision

Between-arm differences are in recorded ADL time units. All numeric differences below are group 2 minus group 1. Lower task-completion time is better according to the protocol.

| Forecast used for adjustment | Held-out RMSE | Adjusted difference | Approximate 95% interval | Standard error |
| --- | ---: | ---: | ---: | ---: |
| Unadjusted comparison | — | 6.30 | 4.06 to 8.54 | 1.12 |
| Baseline score carried forward | 2.57 | 4.28 | 3.54 to 5.02 | 0.37 |
| Training-fold mean | 5.48 | 6.46 | 4.13 to 8.79 | 1.16 |
| One baseline measure | 2.69 | 4.38 | 3.56 to 5.20 | 0.41 |
| Two-variable ridge regression | 2.74 | 4.47 | 3.64 to 5.30 | 0.41 |
| Empirical kernel regression | 3.15 | 4.96 | 3.94 to 5.97 | 0.50 |
| Unified v17 primary | 3.19 | 5.03 | 3.99 to 6.06 | 0.52 |
| Unified v17 challenger | 3.19 | 5.03 | 3.99 to 6.06 | 0.52 |

The lowest standard error among simple adjustments was 0.37 with baseline score carried forward, compared with 0.52 using the primary neural model. A supplementary conventional ANCOVA that adjusts for the baseline endpoint in the randomized comparison estimated 4.30 (3.53 to 5.06, HC2 interval). The primary metric was held-out prediction error. The precision of the group contrast is a separate outcome. [Computed estimates and diagnostics](scores.json)

Baseline score carried forward had the lowest error among the simple references. Primary minus reference RMSE was 0.617 (paired whole-person bootstrap 95% interval 0.167 to 1.046). Neither setting met the frozen criterion of at least 10% lower error with an upper difference bound below zero. The two transport settings produced the same forecasts to the stored precision. The interval treats the fitted forecasts and selected comparator as fixed. [Frozen protocol](PROTOCOL.md) · [Scores](scores.json)

## Reproduce the participant-held-out analysis

Five folds held out entire participants. The model learned a joint distribution of two baseline measurements and the follow-up outcome from the other four folds, pooling both arms. A fixed Gaussian kernel conditioned generated draws on each held-out participant’s baseline. Shared preprocessing used training values only. The models had no access to allocation when producing prognostic predictions. Neither the neural score nor the classical adjustments estimate individual treatment effects. [Training code](model.py) · [Comparisons](performance.py)

All 20 fold-specific models used the pinned ALZ Unified v17 formulation on ParticleGAN 0.16.2. Each fold had two seeds (22 and 251) and both transport settings (epsilon/rho 0.35/6 and 0.45/7.5), each trained for 3,000 updates. The generator, critic and particle learning rates were 0.014, 0.021 and 0.0406, with 0.15 training jitter and 0.25 draw jitter. The stored metadata include patient counts, input hashes, three training-only diagnostics and held-out prediction hashes. [Exact formulation](../patient_outcomes/formulation.json) · [Checkpoint records](fits) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, use a clean Python 3.11 environment. The data loader downloads the public source to a local cache and verifies its SHA-256. Set `PARTICIPANT_SOURCE_CACHE` to choose the cache directory. The check perturbs held-out outcomes and reverses treatment labels to verify separation. Replay verifies all checkpoint forecasts and regenerates the scores. Add `--refit` to retrain all 20 models.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python research/participant_outcomes/check.py
python research/participant_outcomes/reproduce.py
```
