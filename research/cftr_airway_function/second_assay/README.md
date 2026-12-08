# Can an ivacaftor result tell us which airway assay to run next?

**Keep the second drug measurement in a new donor panel.** In four COPD donors, an earlier ParticleGAN model that always chose a second drug alongside ivacaftor captured the highest measured current in all four. The new model used the measured ivacaftor result to decide whether to stop. It stopped in the donor with the largest additional response and lost 11.16 µA/cm². In a separate five-donor experiment, SK-POT1 improved mucus bead velocity over ivacaftor in every donor. A rule that skipped SK-POT1 when ivacaftor already improved velocity by 1 µm/s missed three of the four additional gains of that size. [Current decisions](donor_decisions.csv) · [Paired mucus measurements](mucus_pairs.csv)

![Held-out assay decisions against the best current in each COPD donor, and forecasts against measured extra bead velocity in five separate donors](second_assay.png)

## Which second drug captured the best current?

Each donor already had an ivacaftor assay. The numerical choices below would determine whether to measure GLPG1837 or icenticaftor in another culture from the same donor. Every row includes the better of the measured drug(s) and vehicle. Gains and shortfalls are in µA/cm².

| COPD donor | Ivacaftor gain | Best gain among all three | Second drug picked by archived separate models | New model’s decision after seeing ivacaftor | Gain available after that decision |
| --- | ---: | ---: | --- | --- | ---: |
| D4 | 1.86 | 1.86 | GLPG1837 | Measure GLPG1837 | 1.86 |
| D5 | 4.54 | 4.54 | GLPG1837 | Stop | 4.54 |
| D6 | 0.01 | 0.57 | Icenticaftor | Stop | 0.01 |
| D7 | 0.87 | 12.03 | GLPG1837 | Stop | 0.87 |

The frozen separate-drug ensemble used vehicle current alone to rank alternatives. With two assays per donor it captured the full-panel best in all four. Ivacaftor itself was best in D4 and D5, so only two second choices could change that result. Four of the 16 equally likely allocations of a second drug also capture all four maxima. Both fixed pairs containing ivacaftor preserved at least 89% in every donor whose full-panel gain reached 1. Fixed GLPG1837 missed just 0.56 in D6, whereas fixed icenticaftor missed 1.32 in D7. The separate model’s D6 choice switched with seed and checkpoint. Its 3,000-update ensemble margin there was 0.53. This is a candidate for a blinded comparison against the two fixed pairs. [All 16 allocations](all_second_choices.csv) · [Seed-level rankings and margins](earlier_model_choices.csv)

The primary rule using the ivacaftor measurement spent one extra assay across four donors. Its average shortfall from the best was 2.93, identical to ivacaftor alone. The closest training donor gave the same shortfall. Requiring the model to make a second measurement for everyone reduced its mean shortfall to 0.14, equal to fixed GLPG1837. Both seeds stopped for D7. The ensemble still stopped in all nine input combinations when its two measured inputs were shifted within their reported standard errors. The seeds disagreed for D6. The displayed standard errors come from technical replicates. These shifts examine sensitivity and supply no population confidence interval. [Policy scores](decision_scores.csv) · [Input and outcome sensitivity](conditional_input_sensitivity.csv)

After scoring, we tried keeping ivacaftor if its measured gain reached 1 and adding the earlier separate model’s choice otherwise. It used six drug assays across the four donors, versus twelve for the complete panel, and recovered all four maxima. D7 sat only 0.13 below the cutoff. A threshold of 0.5 would have stopped that donor and lost 11.16. The six-assay result uses known outcomes and an exploratory rule. Keep all three measurements when testing it in new people. [Thresholds, choices and distance to each boundary](stop_on_measured_current.csv)

## Does the first response predict extra mucus movement?

All five donors’ cultures moved beads faster with SK-POT1 than with ivacaftor at the matched concentration. Mean vehicle-adjusted velocities were 2.54 and 4.04 µm/s for ivacaftor and SK-POT1, respectively, a mean paired gain of 1.50. The paper reports p = 0.049 for that comparison. The new analysis tests whether the **increment for an individual donor** can be estimated well enough to skip an assay. [Original paired figure](https://doi.org/10.1186/s12931-024-02889-w) · [Individual predictions and errors](prediction_errors.csv)

| Donor | Ivacaftor | SK-POT1 | Observed additional gain | Predicted positive gain, fitting both velocities | Predicted positive gain, fitting the increment directly |
| --- | ---: | ---: | ---: | ---: | ---: |
| P1 | 0.11 | 2.66 | 2.56 | 1.42 | 0.92 |
| P2 | 0.61 | 1.52 | 0.92 | 1.65 | 1.40 |
| P3 | 1.06 | 2.12 | 1.06 | 0.89 | 1.74 |
| P4 | 4.29 | 5.61 | 1.32 | 0.00 | 1.60 |
| P5 | 6.65 | 8.30 | 1.65 | 0.00 | 1.48 |

The absolute-velocity model requested two of five extra assays. It missed three of four additional gains of at least 1 µm/s. Fitting the increment directly reduced mean absolute error for the second drug’s velocity from 1.74 to 0.65 µm/s. It still stopped testing in P1, whose extra gain was the largest at 2.56. Both seeds agreed on each decision in this endpoint. Carrying forward the mean of the four training donors’ **paired gains** had 0.60 µm/s error and requested all five measurements. The mean squared probability errors (Brier scores) for a 1 µm/s additional gain were 0.783, 0.433 and 0.250 for the absolute model, gain model and paired mean baseline using its empirical event frequency, respectively. The nearest donor’s paired gain gave 0.52 µm/s error but missed two qualifying gains. [Model and baseline scores](forecast_scores.csv) · [Checkpoint decisions](decision_scores.csv)

Training lacked high and low responders in the corresponding held-out folds. For P4, seed 22 generated first responses only from about 0.55 to 1.87 µm/s with the absolute-velocity representation, even though 4.29 was measured and the other real donors spanned 0.11–6.65. The extrapolations help explain why the second-drug predictions could land below an already measured first-drug response. The study supports including SK-POT1 in a direct transport comparison with ivacaftor in COPD-derived cultures. A benefit across additional COPD donors with preserved epithelial function and a measured, tolerable exposure would change its priority for further development. [Coverage of measured inputs by training donors and generated draws](support.csv)

## What the measurements support

The electrical experiment used bronchial cells from people with GOLD II–III COPD. The seven original donors averaged 53 pack-years and 44% predicted FEV₁. Four had all three drug measurements, each at an acute nominal 5 µM in separate assays. The three untested donors had low original baseline currents, from 2.30 to 3.86 µA/cm². Their responses and their individual smoking cessation histories are unknown. Technical inserts supply the error estimates for each cultured donor. They do not add independent people. [Original COPD study and Table S2](https://doi.org/10.3390/ijms27198803) · [Donor characteristics](../donors.csv) · [Measured currents and standard errors](../measured.csv)

The transport experiment used smoke-exposed primary bronchial cultures from nonsmoking donors. It compared 1 µM ivacaftor and 1 µM SK-POT1 in separate cultures, with matched vehicle background subtracted. Figure 5B(ii) shows five paired donor means, each based on four to five cultures. The line from the smallest ivacaftor response crosses two others. Ignoring the lines changes which donors benefited most from the second drug. Figure 5B(i) has four exposure-control pairs and supplies no identifier linking those four people to the five treatment pairs. The tracking procedure selected motile beads in surface liquid and excluded mostly immobile beads caught further above the cilia. This endpoint measures tracked bead movement. The patients’ ability to clear mucus from a whole lung requires separate evidence. [Original Fig. 5 and measurement description](https://doi.org/10.1186/s12931-024-02889-w) · [Paired velocities and marker coordinates](mucus_pairs.csv) · [Source extraction](transport.py)

Human airway exposure matters for both experiments. A 12-week randomized COPD trial found no clear ivacaftor advantage on whole-lung mucociliary clearance, lung function or symptoms. Mean peak total plasma ivacaftor was about 1.77 µM, with substantial protein binding. Adverse events were reported in 19/29 participants taking ivacaftor and 6/10 taking placebo. The trials and cell figures supply no matched free airway concentration, human tolerability, or daily-function benefit for SK-POT1. An acute current or higher bead velocity in cultured cells cannot establish repair of smoking-damaged lung. [Independent randomized trial](https://doi.org/10.1164/rccm.202407-1302OC) · [Measured functional and safety outcomes for the clinical compounds](../README.md#how-far-did-the-airway-result-translate)

## How the forecasts were made

Each electrical training row represents one donor’s vehicle current and three drug effects above that same vehicle. Each transport training row represents one person’s two culture measurements. ParticleGAN learned the joint donor vector. All coordinate means and scales came from the three or four other donors. The prediction step retained the nearest quarter of 4,096 draws for each seed given the first measured result. In the electrical experiment it could also use vehicle current. The extra-gain rule averaged the positive difference beyond the donor’s best result already measured, including vehicle, to decide whether to spend the next assay. With two alternatives, it selected the one with the highest expected additional gain. The paired-gain transport variant learned the additional velocity directly. [Protocol and amendments](PROTOCOL.md) · [Model](panel.py) · [Forecasts](predictions.csv) · [Frozen choices](selections.csv)

The 56 new fits used ParticleGAN 0.16.2 and byte-identical ALZ Unified v17 settings. All 28 same-seed primary/challenger pairs were identical across their archived arrays. A fresh refit for each of the three model representations reproduced all archived arrays. An independent pixel rendering reproduced the five paired velocities within 0.023 µm/s. Recomputing draw selection with a different algorithm reproduced the final primary probabilities and decisions. [Verification](verify.py)

All comparisons are retrospective. We knew the four COPD response panels from earlier work and saw the five linked transport responses before fitting. Leave-one-donor-out fitting keeps the held-out response out of its model but cannot undo that knowledge. No measurements link the two studies, and neither study measures an individual’s response to a combination treatment. Numerical thresholds in µA/cm² and µm/s apply only to their respective assays. Draws and seeds cannot increase the sample size. [Threshold and donor results](donor_decisions.csv) · [Full scores](decision_scores.csv)

## Replay

Run the following in this directory with the [repository environment](../../../requirements.txt), SciPy, Pillow, Matplotlib and Poppler. The transport reader downloads and checks its source PDF when its path is absent. Every command compares its output to the committed result by default. Add `--write` to regenerate it. Every fit verifies the current PyPI release, wheel contents and canonical formulation.

```sh
python -B panel.py --first-measurements
python -B transport.py /tmp/tanjala-transport.pdf
python -B predict.py
python -B evaluate.py
python -B input_sensitivity.py
python -B second_choices.py
python -B verify.py /tmp/tanjala-transport.pdf
python -B figure.py
```

To repeat a fit, run `python -B panel.py --donor D4 --variant primary --seed 22`. Donors D4–D7 support the primary and challenger settings. Donors P1–P5 also support `gain_primary` and `gain_challenger`. Seeds are 22 and 251. Archive comparison covers generator, critic, prior and draws at all three checkpoints. [Weights](weights) · [ALZ Unified v17 formulation](../../replication_priorities/inputs/formulation.json)
