# Forecasting exacerbation prevention in COPD

The pooled trial median had lower held-out error than either ParticleGAN setting. A direct randomized comparison found fewer patients experienced an exacerbation with tiotropium than with salmeterol. A four-year trial showed that the treatment decision changes with the outcome chosen. Preventing repeated exacerbations and slowing lung-function decline gave different results.

A separate same-drug replication study examines replication across exacerbation-prevention trials. [Replication results](../trial_replication/README.md)

## Trial-level validation

The Baker dataset contains 39 publication labels and 94 arms. Four reports compared only active treatments. Donohue 2002 was included in Brusasco 2003 and Casaburi 2000 in Casaburi 2002. We retained the fuller pooled reports as single clusters, recorded the excluded arms, and refit before scoring. The resulting 33 eligible clusters contained 48 placebo-controlled contrasts. All four prespecified treatment classes had support. Twenty-two clusters entered fitting and 11 reserved clusters supplied 14 scored contrasts. Shared controls stay within the same split and bootstrap cluster. Baseline exacerbation risk, follow-up duration, event definitions and background therapy differ between trials. Aggregate records do not identify individual smoking cessation or treatment response. [Baker et al.](https://doi.org/10.1592/phco.29.8.891) · [Pinned source arm counts](https://raw.githubusercontent.com/wviechtb/metadat/143503b13d2310bf323b4f4e75a9bc74c909fc8b/data-raw/dat.baker2009.txt) · [Overlap audit](https://pmc.ncbi.nlm.nih.gov/articles/PMC6544812/) · [Exclusions](excluded.csv)

| Forecast | Mean absolute error | Correct direction, trial-weighted |
| --- | ---: | ---: |
| No effect | 0.490 | 0.0% |
| Pooled study median | 0.383 | 87.9% |
| Class median with two pooled pseudo-trials | 0.401 | 87.9% |
| Unified v17 primary | 0.397 | 87.9% |
| Unified v17 challenger | 0.397 | 87.9% |

Errors are in log risk ratio units. Each study receives equal weight. A zero prediction earns a direction match only for an observed zero. For the primary fit, the mean error difference versus the class-median reference was -0.003 (paired whole-study bootstrap 95% interval -0.026 to +0.020). Both v17 settings missed the prespecified promotion threshold. [Arm-level predictions and observed confidence intervals](reserved_predictions.csv) · [Errors by trial](trial_errors.csv) · [Scores, coverage and uncertainty](scores.json)

## Two treatment comparisons

**Tiotropium versus salmeterol.** POET-COPD included current or former smokers with at least 10 pack-years, moderate to very severe obstruction and an exacerbation in the preceding year. At 52 weeks, 1,277/3,707 (34.4%) assigned once-daily tiotropium by HandiHaler experienced a moderate or severe exacerbation, compared with 1,414/3,669 (38.5%) assigned twice-daily salmeterol by metered-dose inhaler. That is about 4.1 fewer people per 100. The crude RR was 0.89 and the registry’s adjusted estimate was 0.90 (95% CI 0.85–0.95). Primary v17 forecast 0.98, the challenger 0.98, the class-specific empirical reference 0.90 and the pooled forecast 1.00. Time to first event had HR 0.83 and the recurrent-event rate ratio was 0.89. Serious adverse events affected 545/3,707 versus 606/3,669. Pneumonia was more frequent among participants using concomitant inhaled steroids (2.7% versus 1.5%). Steroid exposure was observational in this comparison. [POET-COPD trial](https://doi.org/10.1056/NEJMoa1008378) · [Registry outcomes and harms](https://clinicaltrials.gov/study/NCT00563381?tab=results)

**Tiotropium added to usual therapy.** UPLIFT allowed other respiratory medicines apart from inhaled anticholinergics. Over four years, 2,001/2,986 (67.0%) on tiotropium versus 2,049/3,006 (68.2%) on placebo experienced at least one exacerbation (crude RR 0.983). The no-effect forecast of 1.00 was closest. Primary v17 forecast 0.85, the challenger 0.85, the pooled reference 0.83 and the precision-weighted estimate 0.80. The recurrent-event rates were 0.73 versus 0.85 per patient-year (rate ratio 0.86, 95% CI 0.81–0.91). Differing discontinuation and exposure times complicate the crude four-year risk. Pre-bronchodilator FEV1 declined by 30 mL/year in each arm. The estimated difference in post-bronchodilator decline was 2 mL/year (95% CI −2 to +6). [UPLIFT trial](https://doi.org/10.1056/NEJMoa0805800) · [Registry endpoint definitions and results](https://clinicaltrials.gov/study/NCT00144339?tab=results)

POET and UPLIFT are distinct registered trials outside the fitting and reserved reports. Exacerbation prevention has a clinical comparator with a directly observed benefit in the POET population. A claim that a candidate slows persistent airflow loss needs a longitudinal lung-function endpoint. The current class model has no demonstrated advantage for choosing individuals, drug combinations or a repair intervention.

## Reproduce the forecasts

The entry point uses the ALZ NeuroKO Unified v17 formulation on ParticleGAN 0.16.2. The generator and critic each have two 96-unit tanh layers. Each of two seeds runs 3,000 updates for each transport setting. Effective generator, critic and particle learning rates are 0.014, 0.021 and 0.0406. Training used 0.15 jitter and sampling used 0.25. The primary uses epsilon 0.35 and rho 6. The challenger uses epsilon 0.45 and rho 7.5. Patient outcomes supply new targets for training from scratch. [Exact settings](formulation.json) · [ALZ reference implementation](https://github.com/difflabai/alz-perturb-gan/blob/c47faa214435cd60560d8aecb2145315408a6957/paper_watch/alztest/harness.py) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, use Python 3.11 in a clean environment. The recorded fits used NumPy 1.26.4, pandas 1.5.3 and CPU execution with PyTorch 2.14.1+cu130. `--refit` replaces the four local inference checkpoints. Omitting the flag reloads them and verifies the individual forecasts before regenerating both validation rounds.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/patient_outcomes/reproduce.py
python research/patient_outcomes/reproduce.py --refit
```

The release wheel SHA-256 is `5d5fe74b8c7f3c01897544f8018885e0a91a8e243bfc1c5ea2a017c58cef20a2`. The bundled Baker CSV is byte-identical to the pinned source, SHA-256 `38e3d38737def74e3bd67e2a5630e020793df24298be9933cbc441c2e0039908`. Each fit records its training-table hash, effective rates, three training-error checkpoints and per-condition forecasts. The fixed study split and trial tables allow independent rescoring. The external checks use published studies. None was a prospective clinical test. [Prespecified comparisons](PROTOCOL.md) · [Trial split](split.json) · [Fits and learning curves](fits) · [Second forecast](second_forecast.json)

The project also includes a participant-level reanalysis of home pulmonary rehabilitation. [Participant-level results](../participant_outcomes/README.md)

## When an established treatment is withdrawn

The continuation study tests whether the initiation-trial forecasts carry over after patients have already received treatment. [Fluticasone continuation and withdrawal in COPD](../treatment_withdrawal/README.md)
