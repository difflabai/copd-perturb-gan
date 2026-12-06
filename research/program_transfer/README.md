# Did adding doxycycline help outpatients through a COPD exacerbation?

Among outpatients treated with oral steroids, 24 of 150 assigned doxycycline and 40 of 151 assigned placebo met a secondary definition of treatment failure by day 21. That is 10.5 fewer per 100 (95% CI 1.2–19.6). The primary trial outcome showed no extension of the time to the next exacerbation.

The Spanish amoxicillin–clavulanate trial in mild-to-moderate COPD found clinical cure at days 9–11 in 117/158 assigned antibiotics and 91/152 assigned placebo. The Dutch trial changed the antibiotic to doxycycline for seven days, used oral corticosteroids in both arms and excluded people with fever. Its later analysis counted extra oral steroids, open-label antibiotics, hospitalization or death by day 21. Admissions numbered 0 versus 8, and no participant died by day 21. The original primary outcome was time to the next exacerbation: medians of 148 and 161 days, hazard ratio 1.01 (95% CI 0.79–1.31). Two-week adverse events were recorded in 47/150 and 53/151. These trials support a possible short-term benefit for the measured outpatient outcomes. They give no evidence of a longer exacerbation-free interval with doxycycline or of repair of smoking-related lung damage. [Amoxicillin–clavulanate trial](https://pubmed.ncbi.nlm.nih.gov/22923662/) · [Doxycycline trial](https://pubmed.ncbi.nlm.nih.gov/28483402/) · [Day-21 analysis](https://doi.org/10.1183/23120541.00099-2020)

The more consequential independent result in this panel was in hospitalized people with acute hypercapnic respiratory failure. Noninvasive ventilation plus usual care reduced in-hospital deaths from 24/118 to 12/118 in the ward trial. For nocturnal oxygen in isolated overnight desaturation, INOX remained too imprecise to establish an effect on death or long-term oxygen qualification. For vitamin D, PRECOVID found a recurrent exacerbation rate ratio of 0.90 (95% CI 0.67–1.21). Each result applies to a different treatment decision and population. [Ward ventilation trial](https://pubmed.ncbi.nlm.nih.gov/10859037/) · [INOX](https://doi.org/10.1056/NEJMoa2013219) · [PRECOVID](https://pubmed.ncbi.nlm.nih.gov/35383823/)

## Transfer to four independent clinical comparisons

| Treatment | Independent trial and outcome | Unit of benefit | Earlier result | Calibrated forecast | Observed (95% CI) |
|---|---|---|---:|---:|---:|
| vitamin D | [PRECOVID](https://pubmed.ncbi.nlm.nih.gov/35383823/), recurrent exacerbations | −log(IRR) | 0.06 | 0.07 | 0.11 (-0.19 to 0.40) |
| nocturnal oxygen | [INOX](https://www.nejm.org/doi/full/10.1056/NEJMoa2013219), death or long-term oxygen by three years | per 100 | -6.3 | -6.3 | 3.0 (-9.1 to 15.1) |
| noninvasive ventilation | [Plant ward trial](https://pubmed.ncbi.nlm.nih.gov/10859037/), in-hospital death | per 100 | 19.3 | 18.0 | 10.2 (0.94 to 19.4) |
| outpatient antibiotics | [van Velzen et al., doxycycline](https://doi.org/10.1183/23120541.00099-2020), treatment failure by day 21 | per 100 | 14.2 | 13.1 | 10.5 (1.2 to 19.6) |

Positive numbers favor treatment. The vitamin D row uses the negative natural logarithm of the published hazard or rate ratio. Other rows retain their clinical units. Binary intervals use Newcombe's method for independent proportions, with the published interval retained when supplied. The model was given only the earlier effect and its precision. [Earlier inputs](index.json) · [Randomized comparison inputs](later.json) · [Forecasts and errors](errors.csv)

## Did model calibration improve prediction?

Four earlier respiratory drugs assigned 15.4% weight to ParticleGAN for estimates within the training range. Omitting a single calibration drug changed that weight to between 0% and 67.8%. The fitted mixture beat all three designated comparators on the full panel. Omitting nocturnal oxygen removed its advantage over the empirical kernel. The fixed half-effect control also scored better than the fitted mixture on the full panel. The model failed the rule for routine forecasting.

| Method | Mean absolute error | Root mean squared error |
|---|---:|---:|
| Carry earlier effect forward | 0.770 | 0.804 |
| Zero effect | 1.148 | 1.300 |
| Half the earlier effect | 0.509 | 0.577 |
| Kernel on observed data | 0.722 | 1.084 |
| Linear regression | 0.499 | 0.654 |
| ParticleGAN, all forecasts | 0.522 | 0.645 |
| ParticleGAN challenger | 0.522 | 0.645 |
| ParticleGAN within training range | 0.454 | 0.534 |
| Calibrated shrinkage toward zero | 0.770 | 0.804 |
| Calibrated ParticleGAN mixture | 0.654 | 0.697 |

Errors are in units of the earlier study's standard error, with one vote per program. Both fitted rules use one weight and the same local calibration drugs. The model mixture defaults to the early study outside the development range. The two frozen ParticleGAN variants produced the same forecasts on this panel. The case series is small and was selected retrospectively. Its scores cannot establish accuracy at a new clinic or predict who will benefit. [Weights after omitting each calibration drug](weights.csv) · [Leave-one-program-out errors](scores.csv) · [Sampling uncertainty in paired errors](paired.csv) · [Decision](decision.json)

## Reproduction

The ALZ Unified v17 runs use ParticleGAN 0.16.2, two variants, two seeds per variant and eight drug programs from the other two diseases. The calibration and forecast step reads no later outcomes for the four evaluation programs. Git records that point before numerical scoring. The trial results themselves were public during case selection. [Protocol](PROTOCOL.md) · [Frozen estimates](https://github.com/difflabai/copd-perturb-gan/blob/ea0f885c711b584c43e51bbdabf51d2a6005c416/research/program_transfer/forecasts.csv) · [ALZ formulation](../patient_outcomes/formulation.json)

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/program_transfer/project.py
python -B research/program_transfer/evaluate.py
python -B research/program_transfer/clinical.py
python -B research/verify_formulation.py --check-pypi
```
