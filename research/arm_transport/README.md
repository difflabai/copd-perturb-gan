# What is the early pneumothorax risk after endobronchial valves?

In LIBERATE, 38/128 people assigned Zephyr endobronchial valves had a pneumothorax through day 45, compared with 0/62 assigned standard care. That is **297 additional people with a pneumothorax per 1,000 treated** (95% interval 204 to 381 more). Of the 128 valve recipients, 34 had a serious pneumothorax and four died during those 45 days. Three deaths were linked to pneumothorax. In the independent European TRANSFORM trial used for training, 18/65 valve recipients and 0/32 controls had any pneumothorax in the same window. [TRANSFORM, FDA Table 8](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002C.pdf#page=29) · [LIBERATE, FDA Tables 16 and 17](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002B.pdf#page=32) · [Observed differences and intervals](clinical_effects.csv)

The decision concerns former smokers with severe hyperinflation, heterogeneous emphysema and little or no collateral ventilation in the target lobe. At 12 months, LIBERATE reported treatment differences of +0.106 L in FEV₁, +39.31 m in six-minute walk distance (95% CI +14.64 to +63.98) and −7.05 points on the St George’s Respiratory Questionnaire (95% CI −11.84 to −2.27, lower is better). The estimated proportions achieving at least a 15% FEV₁ gain were 47.7% and 16.8%. The published arm summaries do not identify which people experienced both benefit and harm. The FDA instructions specify hospital observation for the first three nights. [LIBERATE efficacy and safety](https://doi.org/10.1164/rccm.201803-0590OC) · [Device instructions](https://www.accessdata.fda.gov/cdrh_docs/pdf18/P180002C.pdf#page=6)

For patients considered suitable for surgery as well as valves, CELEB randomized 88 people to the two procedures. Only 49 had complete 12-month measurements of the composite disease-severity score (i-BODE). The trial did not demonstrate superior improvement with surgery. It leaves the size of any difference uncertain. The valve-versus-standard-care model here cannot select between the procedures. [CELEB head-to-head trial](https://pubmed.ncbi.nlm.nih.gov/36796833/)

## Can separate arm fits improve prediction?

The treatment endpoint was any pneumothorax through day 45. Each forecast below used source counts alone. Differences use active treatment minus control. Smaller absolute errors and Brier losses are better. The Brier loss gives equal weight to the two randomized arms.

| Forecast | Active risk | Control risk | Difference per 1,000 | Absolute difference error per 1,000 | Mean Brier loss |
|---|---:|---:|---:|---:|---:|
| Joint primary | 25.3% | 0.0% | +253.4 | 43.5 | 0.10531 |
| Separate primary | 28.5% | 0.0% | +284.5 | 12.3 | 0.10445 |
| Source arm proportions | 27.7% | 0.0% | +276.9 | 20.0 | 0.10457 |
| Joint challenger | 10.8% | 0.0% | +108.4 | 188.5 | 0.12213 |
| Separate challenger | 28.5% | 0.0% | +284.8 | 12.1 | 0.10444 |
| Jeffreys smoothing | 28.0% | 1.5% | +265.2 | 31.7 | 0.10462 |
| Pooled source risk | 18.6% | 18.6% | +0.0 | 296.9 | 0.12778 |
| **Observed in LIBERATE** | **29.7%** | **0.0%** | **+296.9** | | |

The arm-specific primary model did not clear the frozen advantage rule. Its paired difference in external Brier loss versus the joint primary fit was −0.00087 (95% bound −0.00396 to +0.00185). Versus the empirical source proportions it was −0.00012 (95% bound −0.00088 to +0.00054). Bounds account for uncertainty in the two external binomial risks, conditional on the frozen predictions. [Full comparisons](comparisons.csv) · [Decision](decision.json)

The separate primary forecast had smaller point errors than both references, but both paired Brier bounds included zero. The trials agreed on the approximate frequency of early pneumothorax. The empirical prediction from TRANSFORM was already within 20 events per 1,000 of LIBERATE. A zero event count among 62 controls still has sampling uncertainty. All four arm-specific primary fits had the same source event-rate error at their 300-, 1,000- and 3,000-update measurements within each fit. [Learning curves](fits) · [Seed forecasts](seed_forecasts.csv) · [Source fit](forecasts.csv)

## Reproduce

The protocol was committed before training. The target trial was public when selected. Each variant uses 3,000 updates per fit, seeds 22 and 251 and 4,096 draws per arm and seed. Two separate fits have twice the aggregate update budget of one joint fit. All twelve fits use the same ALZ `unified_v17` configuration and ParticleGAN 0.16.2 wheel. The primary and challenger differ only in the two configured RHBI parameters. Generating additional draws adds no independent patients. Aggregated arm counts support a population-level comparison and contain no person-level treatment predictors. [Protocol](PROTOCOL.md) · [Source](source.csv) · [Target](target.csv) · [Formulation](../patient_outcomes/formulation.json) · [Released package](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, the integrated replay loads all twelve new checkpoints, verifies the metadata and regenerates eight study files. To refit a single arm in a separate checkout, use `python -B research/arm_transport/train.py fit active primary 22` with single-threaded BLAS.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```
