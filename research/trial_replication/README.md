# Does exacerbation prevention replicate in smoking-related COPD?

An earlier trial of the same drug predicted the five confirmation trials more accurately than ParticleGAN. Dupilumab and mepolizumab each reduced recurrent moderate or severe exacerbations in a defined population with elevated blood eosinophils. Treatment comparisons across different trial populations cannot establish which agent is preferable for an individual.

## Recurrent moderate or severe exacerbations

| Independent confirmation | Active / placebo events per patient-year | Adjusted rate ratio (95% CI) | Observed events averted per 100 patient-years | ParticleGAN at observed placebo rate |
| --- | ---: | ---: | ---: | ---: |
| Dupilumab, NOTUS | 0.86 / 1.30 | 0.66 (0.54 to 0.82) | 44 | 37.0 |
| Mepolizumab, METREO | 1.19 / 1.49 | 0.80 (0.65 to 0.98) | 30 | 30.0 |
| Mepolizumab, MATINEE | 0.80 / 1.01 | 0.79 (0.66 to 0.94) | 21 | 20.3 |
| Benralizumab, TERRANOVA | 1.09 / 1.17 | 0.93 (0.78 to 1.10) | 8 | 24.0 |
| Ensifentrine, ENHANCE-2 | 0.24 / 0.42 | 0.57 (0.38 to 0.87) | 18 | 9.9 |

Individuals can experience several exacerbations. Absolute forecasts in the last column apply the frozen relative effect to the observed placebo event rate, which was unavailable for fitting. ENHANCE-2 followed participants for 24 weeks and annualized its rate. The longer trials followed participants for 52 to 104 weeks. [Observed rates, populations and registry identifiers](confirmations.csv) · [Absolute forecasts](clinical_effects.csv)

**Frequent exacerbations with elevated eosinophils.** NOTUS studied current or former smokers with at least 10 pack-years, chronic productive cough, recurrent exacerbations despite maintenance inhalers and blood eosinophils of at least 300/µL. Dupilumab reduced exacerbations and improved FEV₁. The week-52 SGRQ comparison in NOTUS did not reach statistical significance. Adverse-event incidence was similar across groups. MATINEE found 21 fewer moderate or severe exacerbations per 100 patient-years on mepolizumab added to triple inhaled therapy in patients with eosinophils of at least 300/µL. The symptom and quality-of-life comparisons were inconclusive, and adverse-event incidence was similar. Neither trial measured reversal of smoking-related structural damage. [NOTUS](https://doi.org/10.1056/NEJMoa2401304) · [NOTUS eligibility](https://clinicaltrials.gov/study/NCT04456673) · [MATINEE](https://doi.org/10.1056/NEJMoa2413181)

**Where extrapolation failed.** METREO's 100 mg mepolizumab comparison had a favorable nominal confidence interval but an adjusted P value of 0.07 after accounting for multiple comparisons. Benralizumab 100 mg failed to establish prevention in TERRANOVA's population with blood eosinophils of at least 220/µL. ParticleGAN forecast about three times the observed absolute reduction. Ensifentrine improved the primary lung-function endpoint in ENHANCE-2. Its exacerbation endpoint lay outside the formal testing hierarchy, and the trials excluded concurrent dual long-acting bronchodilation and triple therapy. These trials do not resolve comparative benefit on those maintenance regimens. [METREX and METREO](https://doi.org/10.1056/NEJMoa1708208) · [GALATHEA and TERRANOVA](https://doi.org/10.1056/NEJMoa1905248) · [ENHANCE trials](https://doi.org/10.1164/rccm.202306-0944OC)

**Using a marker to reduce treatment exposure.** CORTICO-COP tested a distinct decision during hospital admission for an acute exacerbation. All 318 participants received systemic corticosteroid on day one. Using daily blood eosinophils to guide subsequent doses reduced median steroid exposure from five days to two. Thirty-day treatment failure occurred in 42/159 versus 41/159 (difference 0.6 percentage points, 95% CI −9.0 to 10.3). Mean days alive and out of hospital at 14 days were 8.9 versus 9.3. This trial supplies an observed steroid-sparing comparator for a future prediction rule, with clinically relevant uncertainty about harm. [CORTICO-COP randomized trial](https://pubmed.ncbi.nlm.nih.gov/31122894/)

## What the model learned

Each forecast starts with a randomized trial of the drug under evaluation. ParticleGAN learned the distribution of effects from the three other drugs’ anchor trials. We then weighted its draws by how well they agreed with the first trial of the drug under evaluation. We committed the numerical forecasts before scoring 5 separate confirmation trials. All results were already public when we chose this retrospective design. [Frozen protocol](PROTOCOL.md) · [Training trials](anchors.csv) · [Frozen forecasts](forecasts.csv)

| Forecast | Mean absolute error | Direction agreement |
| --- | ---: | ---: |
| Earlier trial of the same drug | 0.07985 | 100.0% |
| Zero effect | 0.31991 | 0.0% |
| Gaussian empirical-Bayes prior | 0.13773 | 100.0% |
| Three-point empirical prior | 0.13451 | 100.0% |
| Unified v17 primary | 0.13457 | 100.0% |
| Unified v17 challenger | 0.13457 | 100.0% |

Error is measured in log rate ratio for moderate or severe exacerbations. Each drug program contributes equally after averaging its confirmation trials. The primary model’s error minus the best reference was +0.0547 (paired whole-program bootstrap 95% interval -0.0078 to +0.1396). The two transport settings returned identical forecasts to the stored precision. Neither met the frozen requirement for a 10% error reduction and a paired upper bound below zero. The interval uses only four independent programs and treats the selected reference as fixed. [Program errors](program_errors.csv) · [Scores](scores.json)

The own-drug anchor gave the correct direction in all five confirmation trials and the lowest error across the four programs. Point-estimate direction includes uncertain effects such as TERRANOVA. Smoking-stratified treatment benefit and individual exacerbation risk are unavailable from these aggregate contrasts. The empirical prior closely reproduced the neural forecast with only three observed support points. Individual treatment-response predictions require patient-level validation.

## Reproduce the result

All 16 fits used the shared ALZ conditional architecture with ParticleGAN 0.16.2 and the Unified v17 recipe. Each of the four programs has two independent seed initializations (22 and 251) and two transport settings. Training used 3,000 updates, 64 particles, latent dimension 16 and batch size 64. Effective generator, critic and prior learning rates were 0.014, 0.021 and 0.0406. Jitter was 0.15 during fitting and 0.25 when drawing predictions. The two epsilon/rho settings were 0.35/6 and 0.45/7.5. The training curves at 300, 1,000 and 3,000 updates measure fit to the three historical anchors. [Shared ALZ configuration](../patient_outcomes/formulation.json) · [Per-fit metadata and inference weights](fits) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

Independent refits using only the four anchor rows reproduced all 16 sets of inference weights, per-fit metadata and the frozen forecast file exactly.

From the repository root, install the pinned research dependencies in a Python 3.11 environment and replay the checkpoints. The replay verifies each stored forecast, reconstructs the input effects from the published estimates or arm counts, and rebuilds both scoring tables. Pass `--refit` to fit all 16 models from scratch.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/trial_replication/reproduce.py
```
