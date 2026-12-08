# Can a historical inhaler group predict the absolute benefit of a COPD add-on?

Across five trials of four drugs, the mean absolute error in the background exacerbation rate was **18.5 events per 100 patient-years** using the earlier trial of the same drug and **37.0** using IMPACT’s triple-inhaler arm. The same-drug background also improved ParticleGAN’s estimate for the treated group. Error in the difference between arms increased from 9.83 to 11.84. Using the earlier drug trial’s rate ratio directly gave the smallest benefit error of these comparisons, 8.15.

| Source of expected exacerbations | Treatment estimate | Error in comparison rate | Error in treated rate | Error in benefit |
| --- | --- | ---: | ---: | ---: |
| Same drug | Earlier randomized rate ratio | 18.50 | 14.51 | 8.15 |
| Same drug | ParticleGAN | 18.50 | 15.55 | 11.84 |
| Median of other programs | ParticleGAN | 29.75 | 28.66 | 9.71 |
| IMPACT triple-inhaler arm | ParticleGAN | 37.00 | 32.49 | 9.83 |

All errors are recurrent moderate or severe exacerbations per 100 patient-years. Each drug gets equal weight. Eligibility, background inhalers and exacerbation history differed across studies. [IMPACT](https://doi.org/10.1056/NEJMoa1713901) · [Trial-level forecasts](forecasts.csv)

**Dupilumab in NOTUS.** Among participants with recurrent exacerbations despite inhalers, chronic productive cough and blood eosinophils of at least 300/µL, observed rates were 130 on placebo and 86 on dupilumab, or 44 attacks averted per 100 patient-years. Using the earlier BOREAS placebo rate, ParticleGAN predicted 110, 78.7 and 31.3, respectively. Using TRIBUTE’s triple-inhaler rate lowered the predicted benefit to 14.2. For comparison, the NOTUS investigators planned around 150 placebo events and a 25% reduction, or 37.5 averted. [NOTUS protocol, p. 62](https://cdn.clinicaltrials.gov/large-docs/73/NCT04456673/Prot_000.pdf#page=62) · [NOTUS results](https://doi.org/10.1056/NEJMoa2401304) · [TRIBUTE](https://pubmed.ncbi.nlm.nih.gov/29429593/)

**Ensifentrine in ENHANCE-2.** Participants could enroll without a history of frequent exacerbations. Placebo and treated rates were 42 and 24, a difference of 18. Using IMPACT, the model predicted 91 and 69.6. The resulting difference of 21.4 looked close despite large errors in both arms. For planning enrollment or estimating the burden that would persist on treatment, check both arm forecasts against trials with similar eligibility and maintenance therapy. [ENHANCE trials](https://doi.org/10.1164/rccm.202306-0944OC)

## Reproduce the comparison

This retrospective test pairs the frozen ALZ Unified-v17 ParticleGAN efficacy estimates with historical comparison arms. All trial outcomes were public at design time. Forecasts were saved using source data only, before the scoring step. Neither neural variant met the predeclared requirement to outperform all three simple benchmarks on both treated outcome and benefit across the full panel and each drug omission. [Protocol](PROTOCOL.md) · [Model provenance](../manifest.json) · [Benchmark comparisons](advancement.csv)

From the repository root, verify the saved forecasts and scores with Python’s standard library.

```sh
python3 research/replication_priorities/background_risk/forecast.py
python3 research/replication_priorities/background_risk/score.py
```

[Historical comparison arms](historical.csv) · [Forecasts](forecasts.csv) · [Observed trial arms and sources](observed.csv) · [Trial-level errors](trial_errors.csv) · [Errors averaged by drug](scores.csv)
