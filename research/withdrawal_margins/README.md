# Can an earlier COPD trial establish that withdrawing inhaled steroids preserves lung function?

In SUNSET, switching from long-term triple therapy to two bronchodilators cost an average 26 mL of trough FEV1. The 95% interval ranged from a 1 mL gain to a 53 mL loss, crossing the trial’s 50 mL limit. Borrowing an extrapolated model forecast would have reversed that decision.

## What happened to patients

SUNSET randomized 1,053 people with moderate-to-severe COPD, at least 10 pack-years of smoking and at most one moderate or severe exacerbation in the prior year. Patients switched directly to once-daily indacaterol/glycopyrronium or continued tiotropium plus salmeterol/fluticasone for 26 weeks. The bronchodilator molecules and regimen changed along with steroid withdrawal. The adjusted moderate or severe attack rates were 0.52 versus 0.48 events per patient-year (rate ratio 1.08, 95% CI 0.83 to 1.40). At the continued group’s estimated rate, that interval spans about eight fewer to 19 more attacks per 100 patient-years. This calculation holds the reference rate fixed. Serious pneumonia was recorded in 4/527 versus 3/526. [SUNSET trial](https://pubmed.ncbi.nlm.nih.gov/29779416/) · [Registry results and harms](https://clinicaltrials.gov/study/NCT02603393?tab=results) · [Absolute attack-rate scenarios](sensitivity.csv)

Among 244 participants with baseline blood eosinophils ≥300/µL, SUNSET reported more moderate or severe attacks after the switch (rate ratio 1.86, 95% CI 1.06 to 3.29). This subgroup estimate is imprecise. It does not provide an individual forecast of benefit. In WISDOM, which enrolled patients with severe disease and a prior exacerbation, gradual fluticasone withdrawal while maintaining the same two bronchodilators met its prespecified limit for time to a first moderate or severe attack (hazard ratio 1.06, 95% CI 0.94 to 1.19, margin 1.20). Time to first attack, recurrent attacks and lung function answer different questions. Neither comparison tested quitting smoking as an intervention. [SUNSET subgroup](https://doi.org/10.1164/rccm.201803-0405OC) · [WISDOM trial](https://doi.org/10.1056/NEJMoa1407154) · [Clinical margins and serious events](clinical_margins.csv)

## Does borrowing from the earlier trial change the conclusion?

In WISDOM, post-withdrawal trough FEV1 at 52 weeks was 43 mL lower than with maintenance (SE 13.4 mL). The standardized earlier result of 3.21 exceeded the upper end of the model’s training range, 3.05. The prespecified guard therefore used SUNSET alone. [WISDOM outcome 11](https://clinicaltrials.gov/study/NCT00975195?tab=results) · [Forecasts and training range](forecasts.csv)

Without the range check, the model forecast an 18.2 mL loss. With the default borrowing cap, that would have lowered the upper bound to 48.6 mL and declared the 50 mL margin satisfied. At a true loss of exactly 50 mL, this rule would clear withdrawal in 5.3% of repeated trials with the same standard error. The intended rate was 2.5%. The guarded analysis retained the direct 53 mL upper bound. Exacerbation history and the eosinophil subgroup data remain relevant to treatment decisions.

| Evidence used | Estimated loss (mL FEV1 lost) | Upper 97.5% bound | Margin cleared | Chance of false clearance at the margin |
| --- | ---: | ---: | --- | ---: |
| Later trial alone | 26.00 | 53.00 | No | 2.50% |
| Prior centered on zero harm | 20.80 | 44.95 | Yes | 9.96% |
| Earlier trial estimate | 29.40 | 53.55 | No | 1.95% |
| Half the earlier estimate | 25.10 | 49.25 | Yes | 4.71% |
| Linear regression | 23.91 | 48.06 | Yes | 5.86% |
| Observed-data kernel | 26.13 | 50.28 | No | 3.86% |
| ParticleGAN, unguarded | 24.43 | 48.58 | Yes | 5.33% |
| ParticleGAN, with training-range check | 26.00 | 53.00 | No | 2.50% |

The threshold is 50 mL. The upper bound uses the trial estimate alone in the first row and a normal prior in the borrowing rows. At the primary cap, the prior can contribute up to 20% of the combined precision. We hold the earlier results and the new trial’s standard error fixed. The last column describes repeated trials when the true harm is exactly the margin. It is not the chance of harm to an individual. The two ParticleGAN settings gave identical estimates. [Estimates across margins and borrowing weights](borrowing.csv) · [Forecast errors](errors.csv) · [Outcomes under alternative true effects](operating.csv)

### Calibrating the decision

Let the later estimate be `y`, its standard error `s`, the historical center `c`, the maximum acceptable loss `m`, and the prior-to-trial precision ratio `r`. The nominal rule clears withdrawal when `y < m + r(m − c) − 1.96 s √(1+r)`. With a fixed earlier study, the chance of clearing a true loss of `m` depends on both the forecast and the margin. To retain a 2.5% conditional error under the normal approximation for every fixed prior, the cutoff for `y` must return to `m − 1.96 s`. Thus calibration gives the same decision as the later trial alone in this one-dimensional comparison. This result is conditional on the stated sampling model and standard error. [Decision calculation](evaluate.py) · [Calibrated results](decision.json)

## Reproduction

Seven forecasts were frozen from the earlier contrast before the numerical comparison with the later trial. The outcomes of these published trials were available while writing the design. The four saved ParticleGAN fits use the ALZ Unified v17 formulation, two seeds per setting, and eight development drug programs from the other two diseases. Statistical transfer between those programs and withdrawal studies is uncertain. A shared-range check tests only the historical estimate divided by its standard error. [Analysis protocol](PROTOCOL.md) · [Forecast snapshot](https://github.com/difflabai/copd-perturb-gan/blob/95b29d2/research/withdrawal_margins/forecasts.csv) · [Shared formulation](../patient_outcomes/formulation.json)

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/withdrawal_margins/project.py
python -B research/withdrawal_margins/evaluate.py
python -B research/withdrawal_margins/clinical.py
python -B research/withdrawal_margins/sensitivity.py
python -B research/verify_formulation.py --check-pypi
```
