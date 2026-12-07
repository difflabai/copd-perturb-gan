# How well did BOREAS predict improvements in daily breathing and respiratory health in NOTUS?

The trials studied dupilumab added to maintenance inhalers in people with elevated blood eosinophils and recurrent exacerbations. Among participants with baseline post-bronchodilator FEV1 at least 50% predicted, 9.1 more people per 100 on dupilumab than on placebo had a 15-point respiratory-health improvement in NOTUS. The separate-arm model forecast 7.8 and the original BOREAS frequencies forecast 8.1. For a large breathlessness improvement, NOTUS saw 0.45 more responders per 100 and the separate-arm model forecast 11.45. [German Federal Joint Committee assessment, pages 6–7](https://www.g-ba.de/downloads/39-1464-7060/2025-02-06_AM-RL-XII_Dupilumab_D-1086_EN.pdf#page=6) · [Patient counts and uncertainty](../daily_function/README.md)

| Week-52 improvement in NOTUS | Observed active minus placebo, pp (95% CI) | Shared weights | Separate weights | BOREAS frequencies | Frequencies shrunk halfway to pooled |
| --- | ---: | ---: | ---: | ---: | ---: |
| Breathlessness, E-RS decrease ≥2.55 | +0.45 (−7.9 to +9.0) | 0.0 | +11.45 | +9.82 | +4.91 |
| Respiratory health, SGRQ decrease ≥15 | +9.10 (−0.1 to +18.2) | 0.0 | +7.85 | +8.14 | +4.07 |

The two outcomes share participants. Restoring separate treatment arm predictions improved the respiratory-health difference and increased the breathlessness error. The second trial’s interval for breathlessness includes a clinically relevant gain as well as a disadvantage.

## Does baseline airflow obstruction identify who gets more relief?

The sponsor’s published full-trial tables and subgroup tables use thresholds of 1.85 points for breathlessness and 12 points for respiratory health. We matched thresholds and missing-data rules within each trial before subtracting the higher-FEV1 counts from the full population. BOREAS used all randomized participants. NOTUS used those who had the opportunity to reach week 52 at the interim cutoff. Missing questionnaires counted as no response. The sponsor identifies the complementary baseline group as having FEV1 below 50% predicted. This is an exploratory comparison using unadjusted counts. [Population definition, PDF page 118](https://www.g-ba.de/downloads/92-975-7825/2024_07_25_Modul4J_Dupilumab.pdf#page=118) · [Higher-FEV1 breathlessness counts, page 156](https://www.g-ba.de/downloads/92-975-7825/2024_07_25_Modul4J_Dupilumab.pdf#page=156) · [Higher-FEV1 SGRQ counts, page 215](https://www.g-ba.de/downloads/92-975-7825/2024_07_25_Modul4J_Dupilumab.pdf#page=215) · [Full trial tables, PDF pages 1024, 1070, 1214 and 1260](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1024)

| Additional week-52 responders per 100 (95% CI) | BOREAS, FEV1 ≥50% | BOREAS, FEV1 <50% | NOTUS, FEV1 ≥50% | NOTUS, FEV1 <50% |
| --- | ---: | ---: | ---: | ---: |
| Breathlessness, E-RS decrease ≥1.85 | 14.3 (6.6 to 21.7) | 6.9 (−0.8 to 14.6) | 4.2 (−5.1 to 13.5) | 6.1 (−2.5 to 14.5) |
| Respiratory health, SGRQ decrease ≥12 | 8.7 (0.1 to 17.1) | 5.3 (−2.6 to 13.1) | 9.4 (−0.4 to 19.0) | 10.2 (1.0 to 19.1) |

All four approximate 95% intervals for the difference in treatment effect between airflow subgroups crossed zero. The smallest and largest observed between-group differences were −7.4 and +1.9 points (lower minus higher FEV1). The results are too imprecise to use the 50% cutoff to select patients for symptom relief. Within-group intervals use Newcombe’s method. The between-group interval uses the four disjoint binomial arms and a normal approximation. The available full-trial tables use different thresholds from the frozen forecasts, so the lower-FEV1 group remains unscored for the 2.55- and 15-point outcomes. [Source counts](airflow_counts.csv) · [Derived arm counts and intervals](airflow_effects.csv) · [Between-group contrasts](airflow_interactions.csv) · [Assessment record describing the additional full-trial tables](https://www.g-ba.de/downloads/40-268-11408/2025-02-06_AM-RL-XII_Dupilumab_D-1086_ZD.pdf#page=127)

## Reproducing the forecasts

The comparison reuses the four published shared fits per outcome and adds eight separate-arm fits per outcome. Both approaches use the same ALZ Unified v17 architecture, ParticleGAN 0.16.2, two transport settings and seeds 22 and 251. The separate approach fits one model per randomized arm on the development counts alone. At 1,500 updates per arm it matches the shared model’s total of 3,000 updates. Continuing to 3,000 per arm doubled the total updates and gave the same primary positive-draw forecasts at the reported precision. The tables use the average of the two primary seed forecasts. Continuous predictions, the challenger, arm-level errors and simple baselines are available in the score files. These are retrospective checks on published outcomes. [Protocol](PROTOCOL.md) · [ALZ configuration](../inputs/formulation.json) · [Development counts](development.csv) · [Forecasts](forecasts.csv) · [Scores](scores.csv)

From the repository root, check the saved results offline with the first command. Use the pinned training dependencies to repeat the fits and verify the current PyPI wheel. [Dependencies](../risk_readout/requirements.txt)

```sh
python3 research/replication_priorities/arm_sharing/evaluate.py
python3 research/replication_priorities/arm_sharing/airflow.py
python3 research/replication_priorities/arm_sharing/train_arms.py breathlessness --check-pypi
python3 research/replication_priorities/arm_sharing/train_arms.py respiratory_health --check-pypi
```
