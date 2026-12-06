# Which inhaler comparisons reduce COPD exacerbations?

In severe COPD with recurrent exacerbations, adding fluticasone to salmeterol produced 81 fewer patients with an exacerbation and 31 additional suspected pneumonia cases per 1,000 over 44 weeks. The primary ParticleGAN forecast missed the direction of the exacerbation difference. Against tiotropium, the combination produced similar recurrent exacerbation rates over two years and more reported pneumonia.

## Direct treatment evidence

**Fluticasone/salmeterol versus salmeterol.** Kardos randomized 994 people with severe COPD and recurrent exacerbations. Over 44 weeks, 210/507 and 241/487 experienced at least one exacerbation. The difference was 81 fewer patients per 1,000 (95% interval 19 to 142 fewer). Annual moderate or severe exacerbation rates were 0.92 and 1.40. Investigators reported 23 versus seven suspected pneumonia cases, with no requirement for radiographic confirmation. This corresponds to 2.6 fewer patients with an exacerbation per additional suspected pneumonia case at the observed margins. The calculation gives equal weight to each case of a given type. Individual overlap and severity are unknown. [Kardos et al.](https://doi.org/10.1164/rccm.200602-244OC) · [Baker arm counts](../patient_outcomes/baker.csv)

**Fluticasone/salmeterol versus tiotropium.** In INSPIRE, Baker’s extraction records 408/658 versus 392/665 experiencing at least one exacerbation over two years. The primary report gives annual exacerbation rates of 1.28 and 1.32 (rate ratio 0.967, p = 0.656). Reported pneumonia occurred in 50/658 versus 24/665, or 40 more per 1,000 (95% interval 15 to 66 more). The hazard of withdrawing was 29% higher with tiotropium, complicating comparisons of crude cumulative risks. The two trials of fluticasone/salmeterol support different conclusions about benefit because they used different comparators. [INSPIRE, Tables 2 and 4](https://doi.org/10.1164/rccm.200707-973OC)

**Tiotropium versus salmeterol.** The 12-week Briggs study primarily assessed lung function. Exacerbations affected 30/328 and 36/325, or 19 fewer per 1,000 (95% interval 66 fewer to 27 more). In the later, larger POET-COPD trial of current or former smokers with a prior exacerbation, 1,277/3,707 and 1,414/3,669 experienced a moderate or severe exacerbation by one year, or 41 fewer per 1,000 (95% interval 19 to 63 fewer). Its primary time-to-first-event hazard ratio was 0.83 (0.77 to 0.90). The short van Noord comparison of tiotropium and formoterol used a crossover design. Its marginal counts, 4/70 and 14/69, lack the within-person pairing needed for a paired interval. These two studies are shown separately from the primary score. [Baker dataset and references](https://wviechtb.github.io/metadat/reference/dat.baker2009.html) · [POET-COPD](https://doi.org/10.1056/NEJMoa1008378) · [POET registry results](https://clinicaltrials.gov/study/NCT00563381?tab=results)

## Predictions from placebo-controlled trials

The training set contains 33 independent study clusters. Placebo-controlled trials from both partitions of the earlier study enter this refit. Each direct trial stays outside model fitting and tuning. The validation is retrospective and some direct results appeared in earlier reports. Leave-one-source-trial-out validation selected two pooled pseudo-trials per class. Each forecast subtracts the comparator’s placebo-relative effect from the active treatment’s. Lower values favor the active drug. All prespecified comparisons had sufficient source data. [Training data](development.csv) · [Frozen protocol](PROTOCOL.md) · [Source validation losses](source_cv.csv)

Values below are log risk ratios. The score gives each primary direct trial equal weight.

| Direct trial | Observed | Primary | Challenger | Learned pooling | Random effects | Class mean | No difference |
|---|---:|---:|---:|---:|---:|---:|---:|
| Briggs 2005 | -0.192 | -0.005 | -0.007 | -0.248 | -0.108 | -0.283 | +0.000 |
| Kardos 2007 | -0.178 | +0.014 | +0.017 | -0.051 | +0.000 | -0.044 | +0.000 |
| Wedzicha 2008 | +0.051 | +0.019 | +0.024 | +0.197 | +0.108 | +0.239 | +0.000 |
| **Mean absolute error** | | 0.137 | 0.135 | 0.110 | 0.106 | 0.138 | 0.140 |

The primary model forecasts differences close to zero for all three comparisons. The random-effects reference has the lowest mean error across the three. The model also attenuates the tiotropium advantage in POET, where its predicted crude risk ratio is 1.00 after rounding versus 0.89 observed. The prespecified superiority rule requires smaller error and a two-sided sign-test p < 0.05 against both no difference and learned pooling. With 3 independent primary comparisons, even unanimous wins could only reach p = 0.25. Applicability depends on similarities in treatment, severity, exposure and follow-up across studies. [All trial-level forecasts and errors](scores.csv) · [Paired comparisons](comparison.csv) · [Clinical calculations](clinical.json)

## Reproduce

The four new fits use the ALZ `unified_v17` recipe in ParticleGAN 0.16.2. The primary and challenger each run 3,000 updates with seeds 22 and 251. Each condition’s forecast averages the two seed-specific medians from 512 draws per seed. The archived fits record the training file hash, effective optimizer rates, learning curves and forecasts. From the repository root, run the following commands. [Shared settings](../patient_outcomes/formulation.json) · [Checkpoint receipts](fits) · [Release](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python research/replay_treatment.py
```

To refit one seed, run `python research/head_to_head/train.py fit primary 22` with the recorded dependencies and single-threaded CPU math. The full replay verifies all four archived fits and regenerates the eleven reported files.
