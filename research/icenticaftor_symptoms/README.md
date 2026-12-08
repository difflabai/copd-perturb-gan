# Can icenticaftor’s cough and sputum effects be predicted across COPD trials?

**Pooling doses with ParticleGAN added no useful accuracy over reusing the result at the same dose.** The model predicted essentially zero cough improvement and a 0.78-point sputum improvement on icenticaftor relative to placebo. The independent trial estimated 0.25 and 4.22 points, respectively. Both intervals included worse symptoms and better symptoms on the drug. These data leave the benefit of oral icenticaftor unresolved. [Frozen design](PROTOCOL.md) · [Forecasts committed before target scoring](https://github.com/difflabai/copd-perturb-gan/commit/0fa8293) · [Target registry](https://clinicaltrials.gov/study/NCT04268823?tab=results)

![CASA-Q forecast contrasts and registered independent trial intervals](symptom_forecasts.png)

## Symptoms that people reported at 12 weeks

The source randomized 974 current or former smokers with COPD and chronic bronchitis on triple inhaled therapy. The target enrolled 54 people with GOLD 2–3 COPD, a smoking history of at least 10 pack-years, exacerbations, a positive sputum culture and elevated fibrinogen. It permitted dual or triple background inhalers and stopped early by sponsor decision. Both trials were sponsored by Novartis and compared 300 mg twice daily with placebo. The registry lists 26 active and 28 placebo participants in the target outcome analyses. Twenty-four and 28 completed the study. Individual trajectories, cessation-stratified effects and paired donor–patient records were unavailable. [Source trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449083/) · [Target study design and results](https://www.clinicaltrialsregister.eu/ctr-search/trial/2019-000325-49/results)

| Drug minus placebo, higher favors icenticaftor | ParticleGAN | Same dose in source | Linear trend on log dose | Independent trial (registered 80% interval) |
| --- | ---: | ---: | ---: | ---: |
| Cough symptom score (0–100) | −0.002 | 0.00 | 1.07 | 0.25 (−7.30 to 7.80) |
| Sputum symptom score (0–100) | 0.78 | 0.78 | 1.38 | 4.22 (−3.55 to 11.99) |
| Cough impact score (0–100) | −0.28 | −0.29 | 0.24 | 2.03 (−4.61 to 8.68) |
| Sputum impact score (0–100) | 1.18 | 1.16 | 1.94 | 0.94 (−6.58 to 8.47) |

On the two prespecified symptom outcomes, mean absolute error was 1.844 points for ParticleGAN, 1.845 for the source’s same-dose estimate and 1.833 for the dose trend. Predicting zero scored 2.235, halving the same-dose estimate scored 2.040 and averaging the four dose contrasts scored 2.346. These differences are small relative to trial uncertainty. Both symptoms were measured in the same participants. For secondary SGRQ health-status domains, ParticleGAN averaged 2.99 points of error versus 2.97 for the same dose and 2.31 for zero. The registry rounded target FEV1 arm means and the direct contrast to 0.1 L. Subtracting the displayed arms gives +100 mL, while the displayed direct contrast is 0 mL. They cannot distinguish the two roughly +12 mL forecasts. Target fibrinogen, the primary outcome, differed by −0.203 g/L (registered 80% interval −0.524 to +0.119). [All forecasts](forecasts.csv) · [Arm means and direct target contrasts](target.csv) · [Errors at every checkpoint](scores.csv) · [FEV1 rounding sensitivity](fev1_rounding.csv)

At 24 weeks in the larger trial, 104/218 people on 300 mg and 96/218 on placebo reported better cough and mucus severity. The difference was +3.7 percentage points (approximate 95% interval −5.6 to +12.9). For overall respiratory severity, 72/204 versus 79/216 reported improvement (−1.3 points, −10.4 to +7.9). Visit denominators are those given in the registry. Serious adverse events occurred in 33/250 versus 15/251 in the source and 2/26 versus 0/28 in the target. These counts cover all causes. The larger trial missed its week-12 airflow primary endpoint, so its later respiratory findings remain exploratory. [Patient counts and Newcombe score intervals](patient_counts.csv) · [Dose-ranging registry](https://clinicaltrials.gov/study/NCT04072887?tab=results)

## Which exposure merits a donor experiment?

Icenticaftor increased acute chloride current by 10.71 µA/cm² in one of four tested COPD donors at a nominal 5 µM. The other donors’ changes were −6.54, +0.52 and +0.57. In a subset of 15 trial participants sampled serially on day 15, the mean measured total peak plasma concentration at 300 mg twice daily was 1,870 ng/mL (5.18 µM). Most participants had sparse sampling. The day-15 mean under the wider sampling scheme was 1,320 ng/mL in 198 people. A separate equilibrium-dialysis study measured geometric-mean plasma free fractions of 8.52–9.03% across three healthy matched-control groups. Applying those fractions gives estimated mean free peaks of 0.44–0.47 µM in the serial subset and 0.31–0.33 µM in the wider sample. Neither study measured free drug at the airway epithelium. [Independent donor measurements](../cftr_airway_function/measured.csv) · [Plasma results and calculation](exposure.csv) · [Protein binding, pp. 25–26](https://www.novctrd.com/ctrdweb/trialresult/trialresults/pdf?trialResultId=18083#page=25) · [Free-base molecular weight](https://dmd.aspetjournals.org/article/S0090-9556%2824%2915941-7/fulltext)

The experiment that could change the priority of this drug is a paired test in new COPD donors spanning low and higher baseline currents. Measure mucus movement and viability after an established deficit at verified free concentrations, including the approximately 0.3–0.5 µM plasma-based range and the original 5 µM assay condition. Record medium binding and airway exposure where available. No observation here demonstrates sustained mucus transport on icenticaftor in those four donors, symptom relief for an individual, or lung repair. [Previous donor selection test](../mucus_clearance/README.md)

## Model and reproduction

Training used the four active source dose profiles with complete symptom outcomes (25, 75, 150 and 300 mg). They share a placebo and give four training rows. The 450 mg arm stopped early under an exposure rule. Each row contains log dose and nine group-level contrasts. The first ten-dimensional fit failed a Cholesky factorization. Before extracting target outcomes we amended the design to train in all three independent coordinates of the standardized source matrix. All four original profiles reconstruct to numerical precision. The training and conditioning use source data only. This preprocessing restricts generated profiles to the source’s affine span. The original trial papers and selected outcomes from earlier work were known, so this test is retrospective. [Initial attempt and amendment](https://github.com/difflabai/copd-perturb-gan/commit/c3e2d91) · [Source arm means](source.csv)

Four fits used the current PyPI release, ParticleGAN 0.16.2, and the byte-identical ALZ Unified v17 specification. The trainer checked installed Python sources against the published wheel. The two prescribed settings produced identical weights and draws at matched seeds. Primary symptom errors after 750, 1,500 and 3,000 updates were 1.832, 1.825 and 1.844. At the final checkpoint the 205 nearest draws for each seed covered approximately 299–302 mg. Reloading the weights reproduced all final draws, and new latent samples gave the same rounded sputum prediction. Generated draws describe variation in the fitted model and add no participants. [ALZ specification](../replication_priorities/inputs/formulation.json) · [Seed-specific forecasts](seed_forecasts.csv) · [Fresh model inference](inference_replay.csv)

Use the project Python environment with ParticleGAN 0.16.2, NumPy, pandas, SciPy, PyTorch and Matplotlib, plus Poppler. Run from this directory. The registry and exposure readers hash-check the sources and cache them. Without `--write` the analysis scripts verify the archived outputs. The final command retrains and compares every archived model tensor and checkpoint draw.

```sh
cache=/tmp/copd-icenticaftor-trials-v17
python -B registry.py "$cache"
python -B forecast.py
python -B infer.py
python -B score.py "$cache"
python -B exposure.py "$cache"
python -B fit.py --jobs 4
```
