# Did respiratory quality of life and daily symptoms improve in the same people?

**Three of 24 chlorhexidine recipients and one of 20 placebo recipients met both quality-of-life and symptom-diary thresholds at eight weeks.** The difference in documented joint response was +7.5 percentage points (95% CI −12.8 to +26.5). [CLIMB randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC8672026/) · [Participant records](https://doi.org/10.5061/dryad.m0cfxpp37)

CLIMB randomized people with symptomatic COPD and a smoking history to twice-daily chlorhexidine or placebo oral rinse for eight weeks. We counted people with both a four-point or greater improvement on the St George’s Respiratory Questionnaire (SGRQ) and at least a one-point improvement on the Breathlessness, Cough and Sputum Scale (BCSS) at eight weeks. The one-point diary threshold is exploratory here. Its published interpretation was developed for group means. [BCSS interpretation study](https://www.sciencedirect.com/science/article/abs/pii/S0012369215316779) [CLIMB randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC8672026/) · [Participant records](https://doi.org/10.5061/dryad.m0cfxpp37)

| Linked outcome per randomized participant | Chlorhexidine rinse | Placebo rinse |
| --- | ---: | ---: |
| Met first criterion | 10/24 | 5/20 |
| Met second criterion | 7/24 | 6/20 |
| Met both criteria | 3/24 | 1/20 |
| Joint outcome unresolved owing to missing data | 4 | 1 |

A participant with one recorded failure cannot meet both criteria. Counting every unresolved outcome in turn for or against the active arm puts the observed sample difference between +2.5 and +24.2 percentage points. This range measures missing-data uncertainty within these participants. The 95% interval above measures sampling uncertainty for documented joint response. [All linked counts](observed.csv) · [Estimates](decision.json)

Of the ten chlorhexidine participants with a documented SGRQ response, three also met the diary threshold and seven had a measured diary change below it. Four of the 24 assigned chlorhexidine withdrew or were lost. Median smoking exposure was 50 pack-years in both arms. Six active and seven placebo participants were current smokers. The trial found no significant treatment effect on the primary biological outcome. These results give little support for an oral rinse to relieve COPD symptoms in routine care. An independent trial would need a prespecified symptom endpoint, exposure and tolerability data, and complete follow-up. [CLIMB results and flow](https://pmc.ncbi.nlm.nih.gov/articles/PMC8672026/)

## How well did the model predict both outcomes?

We fit each model on half the participants, predicted response separately for the two randomized arms in the other half, then swapped halves. Each participant was evaluated once. The Brier score is the average squared error of a probability forecast, with lower values better. Both model variants learned the two outcomes jointly. The three comparison rules used counts from the same training participants. [Study design](PROTOCOL.md) · [Individual-weighted scores](scores.csv)

| Forecast | Test half 0 | Test half 1 | All participants |
| --- | ---: | ---: | ---: |
| Training joint rate by arm | 0.0566 | 0.1195 | 0.0880 |
| Product of training marginal rates by arm | 0.0501 | 0.1183 | 0.0842 |
| Pooled training joint rate | 0.0548 | 0.1228 | 0.0888 |
| ALZ Unified v17 primary | 0.0505 | 0.1258 | 0.0881 |
| ALZ Unified v17 challenger | 0.0505 | 0.1258 | 0.0881 |

Neither ParticleGAN variant beat all three simple forecasts in both halves. The arm-level forecasts did not meet the rule for further validation. In a follow-up diagnostic, we held the 4,096 latent draws fixed per seed and switched the treatment label. Raw component values moved, but zero joint classifications changed in any fit. Both variants therefore issued identical arm-specific joint probabilities. The treatment contrast they implied was zero in both held-out halves. [First training half](conditioning0.csv) · [Second training half](conditioning1.csv)

The arm-level frequencies characterize this small trial. They cannot identify which individual benefits from treatment.

## Reproduce

From the repository root in Python 3.11, run the following commands. The replay reconstructs the linked counts from the checksummed participant file and reloads all eight paired-response checkpoints. The PyPI check also compares installed ParticleGAN source files with the hash-verified release wheel.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/verify_formulation.py --check-pypi
python -B research/paired_response/prepare.py
python -B research/paired_response/forecast.py 0
python -B research/paired_response/forecast.py 1
python -B research/paired_response/score.py
```

To repeat a fit in a separate checkout, run `python -B research/paired_response/model.py 0 primary 22`. Each variant ran for 3,000 updates per training half and seed on ParticleGAN 0.16.2. The two seeds, learning rates, transport settings and prior are the same as the ALZ reference. [Formulation](../patient_outcomes/formulation.json) · [Fit records and weights](fits)
