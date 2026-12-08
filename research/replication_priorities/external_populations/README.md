# Do dupilumab outcomes support choosing patients by smoking status?

In the BOREAS and NOTUS trials of eosinophilic COPD, current smokers on dupilumab were more likely than those on placebo to report improved breathlessness at one year. The differences were **11.0 and 12.2 additional responders per 100**. In former smokers they were **10.1 and 0.7 per 100**. The second trial’s difference between smoking groups was 11.5 points, with an approximate 95% interval from −1.9 to +24.8. The first trial showed a difference of only 1.0 point. These observations give little support for using smoking status to select treatment for breathlessness. [Sponsor’s trial tables, BOREAS page 1084](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1084) · [NOTUS page 1274](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1274)

| Week-52 outcome and smoking status at screening | BOREAS, dupilumab vs placebo | NOTUS, dupilumab vs placebo | NOTUS additional responders per 100 (95% CI) | Model forecast | BOREAS forecast |
| --- | --- | --- | ---: | ---: | ---: |
| Breathlessness, current | 32/134 vs 19/148 | 43/129 vs 26/123 | 12.2 (1.2 to 22.8) | 0.0 | 11.0 |
| Breathlessness, former | 104/334 vs 68/323 | 57/233 vs 56/236 | 0.7 (−7.0 to 8.5) | 0.0 | 10.1 |
| Respiratory health, current | 43/134 vs 38/148 | 41/129 vs 31/123 | 6.6 (−4.6 to 17.5) | 0.0 | 6.4 |
| Respiratory health, former | 115/334 vs 87/323 | 87/233 vs 62/236 | 11.1 (2.6 to 19.3) | 0.0 | 7.5 |

Breathlessness response required an E-RS decrease of at least 1.85 points and respiratory-health response an SGRQ decrease of at least 12. Both trials used missing-as-nonresponse. The NOTUS questionnaire analysis included participants eligible to have reached week 52 at its cutoff. The model was trained on BOREAS with a separate condition code for each treatment and smoking group. Its primary readout predicted the same event frequency in all four cells for each outcome. BOREAS arm frequencies gave smaller errors for three of four treatment differences. These four comparisons cover two outcomes in the same participants. [BOREAS SGRQ, page 1038](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1038) · [NOTUS SGRQ, page 1228](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=1228) · [All forecasts](scores.csv) · [Smoking interactions](interactions.csv)

**Severe attacks were uncommon.** In NOTUS, at least one severe attack occurred in 8/142 versus 9/134 current smokers and 13/328 versus 23/331 former smokers during available treatment follow-up. For former smokers the adjusted recurrent severe-attack rate ratio was 0.49 (95% CI 0.24–0.98) in NOTUS and 1.11 (0.52–2.39) in BOREAS. For current smokers it was 0.69 (0.21–2.27) and 0.55 (0.18–1.71), respectively. These estimates cover events requiring hospital admission or intensive observation, or resulting in death. They use the full treatment-period population and the rate models account for treatment duration. A symptom response cannot identify who avoided admission. [Source counts and rate ratios](severe_attacks.csv) · [BOREAS, pages 137–138](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=137) · [NOTUS, pages 307–308](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=307)

Both groups had elevated eosinophils and recurrent exacerbations despite maintenance treatment. These exploratory contrasts apply to participants meeting the trials’ criteria. Smoking status was observed at entry. Estimating a benefit of quitting requires a different design. The within-group risk differences use unadjusted Newcombe intervals. The smoking interaction is the difference of disjoint risk differences with a normal-approximation interval. [Observed treatment effects](effects.csv) · [Related airflow-obstruction analysis at matched thresholds](../arm_sharing/README.md)

## Reproducing the analysis

The eight fits across the two outcomes use ParticleGAN 0.16.2 with the ALZ Unified v17 formulation, seeds 22 and 251, and the fixed primary and challenger settings. Only development-trial group counts entered training. Check the published scores offline with the first command. The second reproduces one setting and seed with the pinned training dependencies and verifies the installed package against PyPI. Repeat for both settings and seeds to check every result. Use `respiratory_health` for the second outcome. [Study design](PROTOCOL.md) · [Training counts](development.csv) · [ALZ configuration](../inputs/formulation.json) · [Dependencies](../risk_readout/requirements.txt)

```sh
python3 research/replication_priorities/external_populations/evaluate.py
python3 research/replication_priorities/external_populations/train_models.py breathlessness primary 22 --check-pypi
```
