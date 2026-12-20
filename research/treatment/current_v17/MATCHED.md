# Can we tell which drug people received from what it did to cells?

**Budesonide showed up in samples from the airway lining. Azithromycin did not show up reliably in sputum.** This held for ParticleGAN and for a simple average. We would keep the budesonide comparison to check future models. We would drop this sputum score as a way of ruling out medicines.

![Budesonide scored higher than the other drug in the airway brushes. Azithromycin did not in sputum. Averaging the cell responses gave at least as clear an answer.](../../../docs/airway-matching.svg)

The question is whether the **average change** in each trial looks more like the response to the right drug than the other drug. We do not identify individuals. We had seen the earlier trial results. We [wrote down the rules](MATCHED_PLAN.md) and [saved the new cell predictions](https://github.com/difflabai/copd-perturb-gan/commit/6784be78227d7b264641919b11415268d3bf31ea) before scoring those predictions in the trials.

## Why this matters for finding treatments

Azithromycin is a useful test of our search. In a [separate clinical trial](https://pubmed.ncbi.nlm.nih.gov/21864166/), selected people with COPD at high risk of flare-ups had fewer of them with azithromycin. Hearing problems were more common. A search that required a positive score in our sputum test could miss that drug. Neither gene test measures how well someone breathes, how much they can do, or the harms they experience. **No new treatment passed a functional test here.**

## What happened in people?

We compared the changes over 12 weeks between groups in two COPD studies. We kept the **same 16,619 genes** in both comparisons, including genes that barely moved. The scores range from −1 for opposite directions to +1 for perfect agreement. The gap is the right match minus the other match. To count, both the right match and the gap had to be convincingly above zero in both studies.

| Study and model | Right match | Other drug | Gap (95% interval) |
|---|---:|---:|---:|
| [Budesonide added to formoterol](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120), ParticleGAN | +.042 | −.033 | +.075 (+.011 to +.101) |
| Same trial, average | +.042 | −.072 | +.114 (+.022 to +.146) |
| Same trial, average after compression | +.042 | −.043 | +.085 (+.018 to +.109) |
| [Azithromycin](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119314), ParticleGAN | −.053 | +.006 | −.059 (−.106 to +.048) |
| Same trial, average | −.055 | +.004 | −.059 (−.114 to +.055) |
| Same trial, average after compression | −.048 | +.004 | −.052 (−.103 to +.052) |

* **Airway brushes, 16 vs 20.** We gave equal weight to current and former smokers. The model's budesonide match was positive (+.012 to +.062). The smaller gap than the average came from how the model scored the *other* drug. The gap was +.100 among former smokers and +.027 among current smokers, with wide uncertainty. We cannot infer a difference in benefit. Shuffling assignments gave a two-sided p of .055 for the overall gap. The signal deserves a repeat.
* **Sputum, 11 vs 13.** The azithromycin match ranged from −.081 to +.024. All 2,496,144 allocations gave a two-sided p of .375 for the gap. Adjusting for the measurement chip brought the gap to −.008. Using blood gave −.047. Restricting the cell experiment to 24 hours gave −.053 with the direct average. None resolved the miss.
* **What moves the answer?** Removing one study participant, cell donor or gene at a time never changed the sign of either main gap. Using 850 shared genes from the smaller panel changed the sputum gap to +.033 (−.147 to +.207). Even there the correct drug scored below zero. A relative win alone can be misleading.

The intervals resample people with the lab predictions held fixed. They leave out uncertainty in source donors and model fitting. Reassigning trial groups asks a separate question about chance agreement. With two drugs and different tissues we cannot tell whether the difference is due to the drug, the sample, the timing or the participants.

## Did we have enough lab data?

We first asked whether the model could predict the change in a new donor's cells. We left out that person's samples at **all** times. The smaller the error within a row, the better. Each row compares the same donors and genes. The two budesonide rows use the same six donors.

| Lab comparison | Direction correct, ParticleGAN | ParticleGAN error | Average | Compressed average | Predict no change |
|---|---:|---:|---:|---:|---:|
| Add budesonide, 6 hours | 6/6 | .07442 | .07357 | .07374 | .10299 |
| Budesonide alone, 6 hours | 6/6 | **.06383** | .06408 | .06413 | .09031 |
| Azithromycin, 24 hours | 4/4 | .03713 | .03758 | **.03648** | .04788 |
| Azithromycin, 6 hours | 2/3 | .05199 | .05111 | .04985 | **.03749** |

**More donors helped.** For the addition, the average's error fell from .123 with one donor to .074 with five. For 24-hour azithromycin it fell from .051 with one to .038 with three. The slight advantage on budesonide alone varied by training run. The model did not beat both averages on either primary lab comparison.

[The budesonide study](https://pubmed.ncbi.nlm.nih.gov/33376135/) used 100 nM with or without 10 nM formoterol. [The azithromycin study](https://pmc.ncbi.nlm.nih.gov/articles/PMC2688381/) used 30 µg/mL on a different side of the cells from the control. We pooled the paired six- and 24-hour observations for training, giving each donor the same weight. These are lab exposures. We do not know the corresponding active amounts at the sampled sites in people.

We also tested [six-hour biopsies from 11 healthy volunteers](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE83233). The budesonide match was stronger (+.211, gap +.129). The cells on both drugs were actually closer to the healthy response than cells on budesonide alone. In the COPD trial the direction of that difference reversed. A [different steroid at six months](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221) gave an inconclusive gap of +.013. [More time points in cell lines](matched/lab_comparisons.csv) help check timing without adding donors. In [one line](https://pmc.ncbi.nlm.nih.gov/articles/PMC6591972/) the exact azithromycin concentration per array is unresolved.

## Reproduce

Use [the airway environment and trial files](AIRWAY.md#reproduce), the [earlier culture files](CILIA.md) and the [drug profiles](../wider_tests/README.md). Set `MED` to a private output folder outside this repository. Run in this directory with ParticleGAN 0.19.0. The mixed-label Unified v21 model uses the [same training settings](LABELS.md) with control and drug as labels. Each fold fits its own 256-gene selection, eight coordinates and mapping back to the full lab panel. We average the two final runs at 3,000 updates and retain earlier checkpoints.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
export PYTHONPATH=..:../trial_effects
python -B -m unittest test_matched
python -B matched_sources.py "$MED"
python -B matched_data.py "$DATA" "$DISARM" "$MED" --check
python -B matched_fit.py "$MED" --prepare --check
python -B matched_fit.py "$MED" --check
python -B matched_fit.py "$MED" --lock --check
python -B matched_predict.py "$MED" --check
python -B matched_trial.py "$DATA" "$DISARM" "$AZ" "$MED" --check
python -B matched_chart.py --check
```

[Lab errors](matched/summary.csv) · [Training size](matched/learning.csv) · [Trial comparisons](matched/trial.csv) · [Scores for each source](matched/scores.csv.gz) · [Omit one donor](matched/donor.csv) · [Decision](matched/verdict.json) · [Earlier disease score](AIRWAY.md)
