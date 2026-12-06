# When does using one inhaler for COPD triple therapy improve how patients feel?

Two blinded trials recorded similar 12-week COPD Assessment Test response with once-daily single-inhaler and multiple-inhaler triple therapy. In the 24-week open-label INTREPID trial, 7.6 more people per 100 had a documented response with the single inhaler. That trial compared complete regimens as used in usual care.

Studies 207608 and 207609 enrolled symptomatic current or former smokers with at least 10 pack-years. Once-daily fluticasone furoate/umeclidinium/vilanterol was compared with twice-daily budesonide/formoterol plus once-daily tiotropium. Both trials used a four-week run-in on the reference regimen, required 80–120% adherence during run-in and used triple-dummy masking. Everyone handled multiple devices. Their primary endpoint was weighted mean 24-hour FEV₁ at week 12, with a −50 mL noninferiority margin. The differences were +15 mL (95% CI −13 to +43) and +11 mL (−20 to +41). The observed safety counts for pneumonia were 5 versus 6 and 2 versus 3, respectively. [Replicate trials, methods and Tables 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7257245/)

The CAT measures COPD health status, and a decrease of at least two points counted as response. For the St George’s Respiratory Questionnaire (SGRQ) the threshold was a four-point decrease. The table gives documented responses per ITT participant. Among participants classified in the second blinded trial, CAT response was 126/344 versus 126/348. If all missing participants could have responded or failed to respond, the ITT difference ranges from −4.92 to +6.01 per 100 before sampling uncertainty. This trial established its lung-function criterion. Its health-status results leave room for differences in either direction. [Primary study tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC7257245/) · [Sensitivity to missing outcomes](missing_bounds.csv)

## Randomized outcomes

Differences are single inhaler minus multiple inhalers per 100 people. Intervals are pointwise Newcombe 95% intervals for crude proportions. Higher response is favorable.

| Trial | Outcome | Single inhaler | Multiple inhalers | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| 207608 at 12 weeks | CAT response | 137/363 | 130/365 | +2.12 (−4.86 to +9.08) |
| 207608 at 12 weeks | SGRQ response | 117/363 | 117/365 | +0.18 (−6.58 to +6.94) |
| 207609 at 12 weeks | CAT response | 126/366 | 126/366 | +0.00 (−6.86 to +6.86) |
| 207609 at 12 weeks | SGRQ response | 124/366 | 119/366 | +1.37 (−5.44 to +8.15) |
| INTREPID at 24 weeks | CAT response | 731/1,539 | 616/1,543 | +7.58 (+4.08 to +11.05) |

## Usual-care comparison

INTREPID randomized 1,545 versus 1,547 people in five European countries to single-inhaler FF/UMEC/VI or clinician-chosen multiple-inhaler triple therapy. The prespecified adjusted odds ratio for CAT response was 1.31 (95% CI 1.13 to 1.51). The registered analysis with complete covariates reports 731/1,539 versus 616/1,543 documented responders. Missing scores for 52 and 92 people, respectively, were imputed for the published adjusted analysis and are listed separately in the registry. Keeping the trial’s intercurrent-event rules, assigning those unclassified outcomes either response gives a crude difference from +1.61 to +10.95 per 100 before sampling uncertainty. The open-label design, different components and clinician-selected comparator mean that device count alone cannot explain the benefit. [INTREPID report](https://publications.ersnet.org/content/erjor/7/2/00950-2020) · [Registered counts, estimand and adjusted analysis](https://clinicaltrials.gov/study/NCT03467425?tab=results)

INTREPID estimated a +50 mL FEV₁ difference (95% CI +26 to +73). The odds ratio for at least one critical inhaler error in the assessed subset was 1.99 (0.87 to 4.53). The trial supports a usual-care health-status benefit for the regimen, while the direction of any effect on technique remains uncertain. [Trial results](https://pubmed.ncbi.nlm.nih.gov/34109236/)

## How much does a small local sample help?

Each method starts with the same source trial. The generators and empirical methods first estimate the event probability in each arm. The robust methods initially give equal probability to borrowing 25 source-informed observations and using a weak local prior. The local sample updates those weights independently in each arm. The fixed empirical method always borrows. The pooled method gives both arms the same source risk. We also evaluate a wholly local estimate. The final scores average over every possible calibration sample of a given size, drawn without replacement, and score the remaining participants. The number of independent trials stays fixed. [Frozen design](PROTOCOL.md) · [Source probabilities](priors.csv)

The first three columns show expected absolute error in the held-out treatment difference, in percentage points. Lower values are better. At zero local patients the held-out group is the entire trial. At larger calibration sizes the remaining observed treatment difference varies across splits.

| Method | No local patients | 25 per arm | 100 per arm | Log loss at 25 per arm |
|---|---:|---:|---:|---:|
| ParticleGAN, primary | 0.00 | 7.25 | 5.50 | 0.6537 |
| ParticleGAN, alternative | 0.00 | 7.25 | 5.50 | 0.6537 |
| Empirical arm risks, robust | 1.02 | 7.40 | 5.54 | 0.6541 |
| Pooled arm risk, robust | 0.00 | 7.29 | 5.51 | 0.6540 |
| Empirical arm risks, fixed | 2.04 | 5.93 | 5.37 | 0.6500 |
| Local patients only | 0.00 | 10.65 | 6.24 | 0.6649 |

At 25 local participants per arm, the primary generator met the prespecified comparison against both the robust arm-specific empirical rule and the wholly local rule. Its primary source risk was 34.55% in both arms. In an exploratory label check across all eight fits, 8 produced some different continuous scores when the treatment label changed, with 0 classification changes among 32,768 paired draws. Every fit produced equal positive counts in the two arms. Any predicted treatment difference after calibration therefore came from local participants. [Paired label audit](label_checks.csv) · [Source draw counts](draws.csv) · [All prespecified comparisons](comparisons.csv)

In the separate pragmatic test, expected difference error at 25 local participants per arm was 8.37 points for the generator, 7.90 for robust empirical borrowing and 6.06 for fixed empirical borrowing. In the blinded replication the fixed empirical method also had lower difference error than the generator. The setting and treatment contrast matter here. [All study settings, strengths and sample sizes](curves.csv)

The calculation conditions on published aggregate counts. It measures prediction error under repeated splits of these particular trials. It cannot establish individual treatment effects or the expected error in every new clinic. Calibration sizes 10 and 50 and borrowing strengths 5 and 100 are available alongside both endpoints. [Full learning curves and borrowing weights](curves.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md). All eight new fits use the [ALZ Unified v17 settings](../patient_outcomes/formulation.json), ParticleGAN 0.16.2, two seeds, two transport settings and 3,000 updates per fit. The source-only freeze uses 4,096 draws per seed and arm. Each draw is synthetic. The independent units for clinical comparisons are trial participants.

```sh
python research/verify_formulation.py --check-pypi
python research/regimen_delivery/train.py prepare
python research/regimen_delivery/analyze.py freeze
python research/regimen_delivery/analyze.py score
python research/regimen_delivery/labels.py
python research/regimen_delivery/missing.py
python research/regimen_delivery/test_borrowing.py
```

Refit the primary endpoint and setting with seed 22 using `python research/regimen_delivery/train.py fit primary primary 22`. The [checkpoint receipts](fits) record the training curves and source hashes.
