# Does high exhaled nitric oxide identify a steroid-responsive COPD treatment decision?

**High fractional exhaled nitric oxide (FeNO) identified a larger fall in the biomarker on a steroid-containing inhaler. Its ability to identify extra symptom relief did not reproduce.** In the second randomized trial, people in the high-FeNO group improved by an average of 2.7 COPD Assessment Test (CAT) points over 12 weeks on each regimen. The additional FEV1 gain with salmeterol/fluticasone over tiotropium was 18 mL (approximate 95% interval −71 to +107 mL). This evidence gives little basis for choosing between those regimens on FeNO alone when the goal is short-term symptom relief. [Randomized arm results](randomized_arms.csv) · [Su trial and Figure 3](https://www.archbronconeumol.org/en-fractional-exhaled-nitric-oxide-guided-therapy-articulo-S0300289621003938) · [Numerical supplement, Table S3](https://ars.els-cdn.com/content/image/1-s2.0-S0300289621003938-mmc1.pdf)

## Did the treatment difference repeat?

Wu and colleagues assigned 112 treatment-naïve patients to an inhaled corticosteroid plus a long-acting beta agonist (ICS/LABA) or a long-acting muscarinic antagonist (LAMA) within FeNO strata. They used 25 ppb as the cutoff. The high group included 20 per arm. Its ICS/LABA patients started with worse CAT scores than the LAMA patients (20.85 versus 15.05) and finished at 13.65 versus 12.15. The larger **change** with ICS/LABA is sensitive to that starting imbalance. Wu included former and never smokers. The report does not specify the treatment duration in its methods. [Wu trial, Tables 1–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6392665/)

Su and colleagues compared two inhalations of salmeterol/fluticasone 25/250 µg twice daily with two inhalations of tiotropium 2.5 µg once daily in an open-label trial. Of 134 analyzed participants, 75 had FeNO ≥23.5 ppb, including 37 on the combination and 38 on tiotropium. Forty-five of 134 were current smokers. The comparisons estimate the effect of assigning the **whole regimens**. Both the steroid and the long-acting bronchodilator differ. [Trial methods and baseline characteristics](https://www.archbronconeumol.org/en-fractional-exhaled-nitric-oxide-guided-therapy-articulo-S0300289621003938)

| Additional combination benefit in the high versus low FeNO group | Frozen prediction from Wu | Su at week 12 (approximate 95% interval) |
| --- | ---: | ---: |
| CAT improvement, points | +4.61 | −0.30 (−4.71 to +4.11) |
| FEV1 gain, mL | +160 | +91 (−56 to +238) |
| FeNO reduction, ppb | +22.16 | +16.70 |

These are differences between two randomized treatment contrasts. For CAT, the high-FeNO advantage of the combination over LAMA was +4.30 points in Wu and zero in Su. The corresponding low-FeNO contrasts were −0.31 and +0.30. Su’s high-group CAT contrast of zero had an approximate 95% interval of −2.14 to +2.14 points, wide enough to include a meaningful difference in either direction. A prediction of zero interaction was closer for symptoms. The prior prediction was closer for the biomarker and slightly closer for airflow. Individual-level uncertainty is wider than uncertainty in a group mean. The displayed intervals propagate rounded arm-level 95% widths assuming independent arms. The printed upper bound for one FeNO arm in Su Table S3 conflicts with Figure 3, so we retain the point estimate and omit that derived interval. The published qualitative conclusion was known before the numerical forecasts were frozen. [Frozen transport test](TRANSFER.md) · [Both studies’ effects and intervals](randomized_effects.csv) · [Forecast errors](interaction_transfer.csv)

## What happened to individual people on budesonide?

Twenty patients at one Japanese center had FeNO above 35 ppb, 23–125 pack-years of smoking exposure and a wide range of baseline airflow limitation. They added dry-powder budesonide, initially 1,600 µg/day, for 28 days. Five reduced the dose after mild hoarseness (four) or nausea (one). Ten diaries had missing adherence information. The public file does not identify which individuals had adverse events. This single-arm study measures change during treatment and has no randomized comparator. [Study and adverse events](https://doi.org/10.29328/journal.aaai.1001020) · [Released workbook](https://doi.org/10.5061/dryad.v15dv41sc)

* Five of 20 gained both ≥100 mL in post-bronchodilator FEV1 and ≥2 CAT points. Eight improved only on symptoms, three only on airflow, and four met neither threshold. Four reported CAT worsening of at least two points. Two began with a CAT score below two. Using a 200 mL airflow threshold produced the same counts.
* The FeNO >50 ppb rule retained two of five joint improvers and missed three. The observed proportion was 2/8 above 50 and 3/12 at 36–50 ppb.
* The released values imply a change greater than 10% over four weeks in the **reference lung volume** used to convert measured FEV1 to percent predicted for eight people. For example, case 9 rises from 0.96 to 2.28 L while the reported percent predicted falls from 75.6% to 42.11%. Four of five joint improvers have this discrepancy. Across all 20, mean gain was 336 mL and median gain 70 mL. Among the 12 records passing the frozen consistency check, mean gain was 11 mL (95% interval −129 to +151) and one person met both thresholds. The source spirometry traces and calculation references would be needed to resolve the discrepancy. [Individual measurements](paired_outcomes.csv) · [Sensitivity analyses](response_counts.csv) · [Paired mean changes](mean_changes.csv)

![Individual changes on budesonide, and the symptom differences between randomized inhaler regimens in two trials.](steroid_response.png)

## What did ParticleGAN predict?

We held out whole people in four folds and froze predictions before scoring the 19 eligible cases. Case 1 was retained for training only because its values were visible during source inspection. Five held-out people had joint improvement. The final ParticleGAN probability model had Brier error 0.195 versus 0.216 for the training prevalence, 0.217 for real neighbors and 0.294 for logistic regression (lower is better). Its advantage over prevalence was 0.021 with a paired 95% bootstrap interval from −0.146 to +0.176. The advance criterion was missed. The paired bootstrap conditions on these fitted models and resamples only 19 people. Early checkpoints had larger error. An exploratory rescore of the unchanged predictions in the 11 held records passing the spirometry check gave error 0.211 for ParticleGAN versus 0.124 for prevalence. Only one of those 11 had joint improvement. [Individual forecasts](forecasts.csv) · [Scoring](model_scores.csv) · [Paired comparisons](paired_model_scores.csv) · [Spirometry sensitivity](reference_sensitivity.csv)

For Su's typical high-FeNO combination profile, the frozen final model predicted **2.4 CAT points of worsening** over four weeks. The arm mean improved by 2.0. The development-mean forecast was 2.7 points of improvement. A typical profile assembled from published summary statistics cannot represent the full patient distribution. The budesonide cohort, background inhalers and steroid exposures also differ. The one-arm model cannot estimate an individual causal steroid benefit. [Frozen external predictions](su_profile_forecasts.csv) · [External errors](profile_trial_comparison.csv)

## Which steroid decision has stronger clinical evidence?

For symptomatic COPD patients with a history of exacerbations, IMPACT directly tested adding inhaled fluticasone furoate to umeclidinium/vilanterol. Over 52 weeks, the moderate/severe exacerbation rate was 0.91 versus 1.21 per patient-year, with a higher hazard of clinician-diagnosed pneumonia on triple therapy (hazard ratio 1.53, 95% CI 1.22–1.92). In the trial’s blood-eosinophil analysis, the exacerbation rate ratio was 0.56 at ≥310 cells/µL and 0.88 at <90 cells/µL. These are modeled subgroup estimates, and the trial's population and outcome differ from the FeNO studies. Exacerbation history, blood eosinophils and pneumonia risk have direct treatment evidence for this prevention decision. [IMPACT randomized trial](https://doi.org/10.1056/NEJMoa1713901) · [Blood-eosinophil analysis and smoking findings](https://pubmed.ncbi.nlm.nih.gov/31281061/)

## Reproduce

Use Python 3.11 with the [research dependencies](../../requirements.txt) and Poppler's pdftotext. The source readers verify the public files by SHA-256. The [16 fits and predictions](https://github.com/difflabai/copd-perturb-gan/commit/8fcdebf) used the latest published ParticleGAN 0.16.2 wheel and the byte-identical ALZ Unified v17 specification. The two settings yielded identical weights at matched seed and fold, giving eight distinct fits. An independent download and fresh training reproduced every saved array. Restoring the models reproduced their predictions. Fresh draws changed the joint-response probability by an average of 0.004. [Analysis plan](PROTOCOL.md) · [Shared formulation](../replication_priorities/inputs/formulation.json) · [Fresh draws](redraw.csv)

Run from this directory to verify the committed outputs.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
feno_cache=/tmp/copd-steroid-feno
python -B fit_feno.py "$feno_cache" --jobs 4
python -B predict_feno.py "$feno_cache"
python -B score_feno.py "$feno_cache"
python -B randomized.py "$feno_cache"
python -B replay_feno.py "$feno_cache"
python -B figure.py
```
