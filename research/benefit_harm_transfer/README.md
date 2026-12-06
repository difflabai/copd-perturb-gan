# Adding roflumilast for COPD with recurrent exacerbations

In RE²SPOND, patients with severe or very severe COPD, chronic bronchitis and exacerbations despite inhaled corticosteroid and long-acting beta agonist therapy (with or without a long-acting muscarinic antagonist) averaged **1.17 vs 1.27 moderate or severe exacerbations per patient-year** on roflumilast versus placebo. The adjusted rate ratio was 0.92 (95% CI 0.81 to 1.04). In the registry, 63 more patients per 1,000 left because of adverse events (40 to 86 more). [RE²SPOND](https://doi.org/10.1164/rccm.201607-1349OC) · [Trial results](https://clinicaltrials.gov/study/NCT01443845?tab=results)

| Add-on roflumilast versus placebo, 52 weeks | Moderate or severe events per patient-year | Primary rate ratio (95% CI) | Recorded adverse-event withdrawals, active vs placebo | Excess per 1,000 (95% interval) |
|---|---:|---:|---:|---:|
| REACT | 0.805 vs 0.927 | 0.868 (0.753 to 1.002) | 82/973 vs 29/972 | +54 (+34 to +76) |
| RE²SPOND | 1.17 vs 1.27 | 0.92 (0.81 to 1.04) | 138/1,178 vs 64/1,176 | +63 (+40 to +86) |

REACT required at least 20 pack-years of smoking. Its primary Poisson analysis had p=0.0529 and its prespecified negative binomial sensitivity analysis gave 0.858 (0.740 to 0.995). The primary efficacy populations were 969 vs 966 in REACT and 1,178 vs 1,174 in RE²SPOND. For severe exacerbations alone, the rate ratios were 0.757 (0.601 to 0.952) and 0.95 (0.75 to 1.19). REACT’s COPD Assessment Test difference was −0.29 points (−0.71 to +0.14). These data leave uncertainty about everyday symptom relief and preventing admission in this add-on setting. REACT’s publication separately reported adverse-event-associated withdrawals in 104/968 vs 52/967. [REACT](https://pubmed.ncbi.nlm.nih.gov/25684586/) · [REACT outcomes and participant flow](https://clinicaltrials.gov/study/NCT01329029?tab=results) · [RE²SPOND outcomes and participant flow](https://clinicaltrials.gov/study/NCT01443845?tab=results)

**Improving tolerability when treatment is chosen.** OPTIMIZE randomized patients to different starting schedules. Starting at 250 µg daily for four weeks before increasing to 500 µg daily led to 81/441 stopping for any reason by week 12, versus 109/443 starting at 500 µg daily. That is **62 fewer discontinuations per 1,000** (95% interval 8 to 116 fewer). This 12-week comparison addresses persistence on treatment. Long-term exacerbation protection with the starting schedules was not established. The U.S. label identifies 500 µg as the maintenance dose and highlights weight loss and psychiatric adverse reactions. [OPTIMIZE](https://pmc.ncbi.nlm.nih.gov/articles/PMC5846760/) · [EMA disposition table, page 42](https://www.ema.europa.eu/en/documents/variation-report/daxas-h-c-1179-x-0035-epar-assessment-report-extension_en.pdf#page=42) · [U.S. label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c9a1d0a8-581f-4f91-a2b8-f419192d0ebf)

## Forecasting the independent trial

We used 27 historical pairs from 33 trials of six inhaled treatments. The historical comparisons measured the proportion with an exacerbation. The target uses a recurrent-event rate on background inhalers. Each pair contributes an earlier effect and a second effect, both divided by the earlier standard error and oriented toward benefit. Ingredients have equal total weight. The new drug program was excluded from fitting. The public confirmation outcome was known when this retrospective test was designed. [Protocol](PROTOCOL.md) · [Historical trials](history.csv)

| Method | Forecast (rate ratio) | Absolute error (absolute log-ratio units) |
|---|---:|---:|
| No added efficacy | 1.000 | 0.083 |
| Carry earlier effect forward | 0.868 | 0.058 |
| Half the earlier effect | 0.932 | 0.013 |
| Ridge regression | 0.953 | 0.035 |
| Kernel regression on observed pairs | 0.912 | 0.009 |
| ParticleGAN primary | 0.930 | 0.011 |
| ParticleGAN challenger | 0.930 | 0.011 |

The observed confirmation estimate was **0.920**. Leaving out one whole ingredient at a time selected **kernel regression on observed pairs** as the simple reference. Both the primary model and the historical kernel estimate were close to the RE²SPOND point estimate. The historical kernel had slightly lower log-scale error. The anchor was inside the historical predictor range. Neither forecast resolves the clinical uncertainty in the randomized primary endpoint. The two ParticleGAN variants gave identical draw hashes within each seed in this experiment. The two seeds are computational repeats. [Forecasts by seed and historical errors](locked.json) · [All scored methods](scores.csv)

The estimated change in benefit from the earlier to the later trial was -0.058 (-0.248 to +0.132) in negative log-ratio units. This approximate 95% interval combines the standard errors of two independent trial estimates. Carrying forward the earlier absolute harm difference missed the later estimate by 8.3 per 1,000. The model trained on efficacy alone. These aggregate trials cannot identify individual responders. [Effect estimates and intervals](effects.json) · [Additional clinical counts and sources](clinical_inputs.csv)

## Reproduce

From the repository root, install the study requirements and run the integrated replay. It reconstructs the historical trial pairs, reloads four checkpoints, verifies their generated draws and reproduces six result files byte for byte.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

For a fresh training run in a separate checkout, run `python -B research/benefit_harm_transfer/model.py fit primary 22` after setting `OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1`. Both variants use ParticleGAN 0.16.2 and the shared ALZ Unified v17 settings, 3,000 updates and seeds 22 and 251. Each seed generates 4,096 simulated historical pairs. The learning-curve measurements at 300, 1,000 and 3,000 updates use training data only. [Formulation](../patient_outcomes/formulation.json) · [Checkpoints and training records](fits) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)
