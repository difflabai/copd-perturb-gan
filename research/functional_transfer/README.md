# Can airway organoid counts predict alveolar recovery?

Keep direct counts of alveolar-type organoids when triaging compounds for smoking-related damage. Across five held-out interventions, ridge regression had lower error than ParticleGAN. The largest observed gain was about 13 percentage points (GSK-114), below the prespecified 25-point cutoff. All four interventions in a separate cAMP panel also fell below the cutoff. These sets cannot estimate sensitivity to a genuinely effective compound.

The Figure S2 comparison uses one pair of measurements per intervention, with nine interventions for training and five reserved by a prespecified hash. Each change subtracts the bar for the corresponding smoke or smoke-plus-DMSO group. The supplement describes bars as medians with SEM. Experiments used mouse epithelial cells in coculture and 5% cigarette-smoke extract. Individual organoids, wells, synthetic draws and training seeds add no independent drug or human-donor observations. [Wu et al.](https://doi.org/10.1126/sciadv.abj9949) · [Original supplement, Figure S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8942365.1/sciadv.abj9949_sm.pdf) · [Dose, vehicle, scale and bar coordinates](bar_coordinates.csv)

## Held-out estimates

| Method | Mean absolute error | True positives | False positives | False negatives |
| --- | ---: | ---: | ---: | ---: |
| Use the proxy directly | 17.327 | 0 | 0 | 0 |
| Development-compound median | 12.178 | 0 | 0 | 0 |
| Ridge regression | 11.123 | 0 | 0 | 0 |
| Unified v17 primary | 11.862 | 0 | 0 | 0 |
| Unified v17 challenger | 11.862 | 0 | 0 | 0 |

Error is measured in percentage points of normalized alveolar organoid count. Counts are per measured drug and dose. Compared with ridge, the primary model’s error difference was +0.739, with a paired whole-compound bootstrap 95% interval of -4.978 to +6.456. Both frozen models missed the promotion rule. The interval describes variation across only 5 held-out compounds and treats their published assay values as fixed. [Prespecified decision](PROTOCOL.md) · [Per-compound errors](errors_by_compound.csv) · [Ranks, classification and uncertainty](scores.json)

## What to retain for treatment research

Figure S4 supplied four more drug identities in the same laboratory. Applied without retraining, both v17 settings predicted a gain of about 7.7 points for each. Measured changes were approximately −4 for forskolin, −3 for IBMX, −5 for dibutyryl cAMP and −1 for olodaterol. All four airway inputs were below the training minimum of −19.8 points, with olodaterol close to that boundary. Mean absolute error was 4.23 points for ridge and 10.97 for v17. The direct measurements distinguish the drugs better than extrapolating from the nearest synthetic neighbors. Olodaterol improved FEV1 in replicated placebo-controlled trials of moderate-to-very-severe COPD. Its human bronchodilator benefit and this culture endpoint answer separate questions. [Frozen follow-up](FOLLOWUP.md) · [Follow-up predictions and outcomes](followup_scored.csv) · [Olodaterol trials](https://pubmed.ncbi.nlm.nih.gov/24966672/)

In Figure 4K, epithelial cells taken from mice after four months of smoke exposure yielded roughly 85 alveolar organoids per well with vehicle, 135 with misoprostol and 170 with iloprost added after exposure (both 3 µM). The air-exposed reference was about 105. These were day-14 culture counts from isolated cells. The positive-control panels report alveolar counts without paired drug-specific airway counts for the same full-duration exposure. They therefore supply direct observations only. [Wu et al., Figure 4J–L](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942365/)

Iloprost is a useful post-smoke assay control. A randomized crossover study in 16 people with COPD and pulmonary hypertension found no improvement in six-minute walking distance after either inhaled dose. Resting oxygenation fell by 1.0 and 2.2 percentage points versus placebo. The product information reports peak serum levels near 100–200 pg/mL after a 5 µg mouthpiece dose. Lung epithelial lining-fluid concentration was unmeasured in this comparison. The next decision requires paired post-exposure measurements in independent human COPD donors with measured local drug exposure. The evidence weighs against promoting inhaled iloprost as a COPD repair treatment from this screen. [Randomized COPD study](https://pubmed.ncbi.nlm.nih.gov/23300624/) · [Iloprost product information](https://www.ema.europa.eu/en/documents/product-information/ventavis-epar-product-information_en.pdf)

The Figure S2 input is the published 1203 × 833 pixel image on supplement page 4. Axis limits are specific to each panel, including truncated axes. Each healthy reference is solvent-matched. Moving both bar tops by one pixel in opposite directions changes an alveolar gain by at most about four points and leaves the five reserved outcomes below threshold. Figure S4B–C uses the original 1203 × 297 image on page 6. For ACSS2 and ACSS2i the panel labels say 10 µM while Table S1 lists 10 mM. The table records the panel labels and the discrepancy prevents a concentration-based inference. Supplement SHA-256 `553da1b4aa4636dc33f5711be5c8bae7a024fb9f70a2c7e80f86295a19eeede1`. [Original supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC8942365.1/sciadv.abj9949_sm.pdf)

## Human trial coverage

The COPD queries returned seven iloprost registrations and zero for misoprostol or 16,16-dimethyl PGE2. One iloprost record posted results. That trial stopped after enrolling two people and reported zero evaluable participants in either group for endurance time. The registry count includes a lung-cancer prevention study in former smokers. These records add no direct evidence for structural repair. A separate randomized crossover study in COPD patients enrolled without selection for pulmonary hypertension also found similar maximal exercise times with placebo and iloprost (9.1 and 9.3 minutes, P=0.31). Across two small exercise studies the organoid gains have not translated to measured exercise benefit. [Terminated endurance trial](https://clinicaltrials.gov/study/NCT01437878?tab=results) · [Separate crossover study](https://doi.org/10.1016/j.rmed.2021.106354)

ClinicalTrials.gov search snapshot from December 5, 2026. Counts include database query matches at any recruitment status. The search omits trials indexed only elsewhere or under other names. The saved study rows distinguish registration from posted results. To refresh the snapshot, run `registry.py <output_directory>` with Python. [Exact search terms](registry_queries.json) · [Counts and query URLs](registry_counts.csv) · [Returned studies and endpoints](registry_studies.csv)

## Reproduce the comparison

Each run uses the ALZ Unified v17 adapter and the ParticleGAN 0.16.2 wheel. The two reference transport settings, two seeds, 3,000 updates and separate training and sampling jitter are recorded in the parent attempt. Both settings gave identical functional forecasts at matched seeds in this dataset. Checkpoints record release, input hashes, effective optimizer rates and development error at 300, 1,000 and 3,000 updates. The fit reads development pairs and the reserved proxy only. The scorer alone joins predictions with the reserved measurements. The separate protocol and forecast commits record the order of this retrospective analysis. [Exact formulation](../patient_outcomes/formulation.json) · [Checkpoints](fits) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, run these commands in a clean Python 3.11 environment. The second command regenerates the inputs, replays all four checkpoints and scores the predictions. Add `--refit` to retrain from scratch.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/functional_transfer/reproduce.py
```
