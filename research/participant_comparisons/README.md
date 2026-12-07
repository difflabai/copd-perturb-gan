# One-year respiratory health after Taking Charge following COPD hospitalization

One year after discharge, 27/28 intervention participants and 24/28 controls were alive. Fifteen intervention participants and sixteen controls answered all ten CCQ items, and one additional survivor in each arm provided partial responses. Complete-questionnaire means were 1.68 and 2.94. In the raw data, summing available items and dividing by ten for everyone with at least one response reproduces the published means and standard deviations (1.65 ± 0.87 and 2.91 ± 1.33). Using each person’s number of answered items instead gives 1.67 and 2.92. Our bounds allow all valid values for each missing item. The primary outcome, moderate or severe exacerbations, had a rate ratio of 0.93 (95% CI 0.69–1.26). The study measured CCQ only at twelve months. The symptom difference warrants replication with more complete questionnaires. This trial enrolled a mixed smoking-history population (43/56 recorded as ever-smokers). The sample and missingness preclude a reliable smoking-specific estimate. [Trial report](https://pmc.ncbi.nlm.nih.gov/articles/PMC10024904/) · [Participant data](https://doi.org/10.7910/DVN/GKH6X6)

After Taking Charge, 15/28 versus 10/28 were alive without a recorded COPD readmission. The intervention arm accumulated 32 hospital-treated exacerbations versus 29 in controls. Trials of other discharge programs produced different effects on acute care. [Second participant outcome and independent evidence](goal_outcomes/README.md)

## Comparison across randomized arms

Clinical COPD Questionnaire at 12 months (0–6, lower is better). The treatment comparison uses two different people, one drawn from each arm. A positive net win fraction means more pairs favor Taking Charge than Control. The difference is expressed in percentage points. Two deaths tie. A living participant ranks above a deceased participant. The [protocol](PROTOCOL.md) specifies the score difference needed for a win and how missing scores enter the bounds.

| Comparison | Result |
| --- | --- |
| Participants randomized, intervention / comparator | 28 / 28 |
| Participants with a complete score or individually recorded death | 16 / 20 |
| Evaluable pairs, intervention wins / ties / comparator wins | 230 / 35 / 55 |
| Net wins among evaluable pairs | +54.7 points (participant bootstrap 95% interval +21.2 to +83.1) |
| All randomized pairs, fixed intervention wins / ties / comparator wins | 296 / 35 / 65 |
| Comparisons whose result depends on an unobserved outcome | 388 of 784 |
| Full randomized cohort, net win bounds | **-19.0 to +78.7 points** |

The bounds cover feasible completions of the measured trial cohort. Population sampling uncertainty remains. The bootstrap describes only the subset with individually known outcomes. Reusing people in cross-arm comparisons does not increase the participant count.

## Predictions in held-out participants

The actual net win fractions in folds 0 and 1 were +69.7 and +33.3 points. The table uses the same units. Each fold contributed half of the final error. The primary model missed the benchmark for prioritizing external confirmation. The lowest simple-baseline error was 27.27 points.

| Forecaster | Fold 0 prediction | Fold 1 prediction | Mean absolute error |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | +18.2 | +38.3 | 28.26 |
| ParticleGAN challenger | +17.6 | +40.4 | 29.62 |
| Each arm’s empirical distribution | +33.3 | +69.7 | 36.36 |
| Pooled arms | +0.0 | +0.0 | 51.52 |
| Halfway between arm and pooled distributions | +16.7 | +34.8 | 27.27 |

Eight fits used ParticleGAN 0.16.2 and the shared [ALZ formulation](../replication_priorities/inputs/formulation.json). Each arm and setting used 4,096 model draws per seed and fold. Of 65,536 living-score draws, 8 fell outside the instrument limits and were clipped before rounding. Draws describe the fitted distributions. Training and validation used different people within the same small trial.

## Reproduce the comparison

Run in this directory with Python 3.11. The first command installs the shared training environment and the reader for the original dataset. Extraction verifies the source SHA-256 and reconstructs anonymous counts by arm and fold. Each fit verifies the installed package sources against the current PyPI wheel and checks the ALZ settings digest. The commands compare against the archived counts, draws and summary by default.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt requests openpyxl==3.1.5
python -B extract.py
for fold in 0 1; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$fold" "$setting" "$seed"
    done
  done
done
python -B score.py
```

[Trial definition](trial.json) · [Fold counts](cohort.csv) · [Results and errors](summary.json)
