# Can airway RNA help predict who loses lung function faster?

**Possibly, in people who quit smoking.** We predicted yearly loss for 33 people with COPD, leaving each person out in turn. Adding a ParticleGAN score to four clinical measures cut average error from **36.7 to 29.5 mL per year**. A simple average of measured RNA got to **30.2**. The gap between the RNA methods is too small to count on.

**This gives us a reason to repeat the test. It doesn’t give us a medicine.** People with COPD in our training group generally quit smoking more recently. After we accounted for this, error rose to **33.0**. The people we tested had no reported quit dates. We can’t tell how much of the signal comes from past smoking.

![In the same 33 former smokers, prediction errors were 36.7 mL per year for clinical information, 30.2 with a simple RNA score, 29.5 with ParticleGAN and 33.0 after adjusting ParticleGAN training for time since quitting.](../../../docs/former.svg)

## What did we predict?

We used the annual change in how much air someone can force out in one second (FEV1). A smaller prediction error means we came closer to the observed rate of loss. **Nobody gained 7 mL of lung function from the model.**

* **Learn the RNA score elsewhere.** We compared airway samples from [22 former smokers](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56341), eight with COPD and 14 without. ParticleGAN 0.19.0 learned the difference in gene activity. We used the same [10,487 genes and model settings](FORMER_PLAN.md) throughout the main comparison. The simple score used group averages in the same training folds.
* **Predict later loss.** Of 57 former smokers with COPD in a [different airway study](https://thorax.bmj.com/content/77/1/31), 33 had follow-up. We estimated the relationship with later loss from 32 people and predicted the last person. We repeated this for everyone. Clinical information was age, sex, lifetime smoking exposure and initial FEV1 as a percentage of expected. We compared the same people with and without RNA.
* **Keep the limits visible.** We chose this follow-up after seeing an association. Our RNA weights were fixed outside the study. We fitted the equation for predicting loss within it. These are retrospective estimates. Repeating the analysis doesn’t add patients.

## Did it beat a good alternative?

| Information used | Average absolute error | Error giving more weight to large misses¹ |
| --- | ---: | ---: |
| Initial FEV1 alone | 33.3 | 40.9 |
| Four clinical measures | 36.7 | 43.5 |
| Clinical measures with a random forest | 31.9 | 39.9 |
| Clinical measures plus simple RNA | 30.2 | 38.0 |
| Clinical measures plus ParticleGAN | **29.5** | **37.2** |
| Same, adjusting RNA training for time since quitting | 33.0 | 41.7 |

¹ Root mean squared error, in mL per year. The [error table](former/forecasts.csv) also includes a regression that shrinks coefficients, giving 35.1 without RNA and 28.4 with ParticleGAN. [Full adjustments](former/adjusted/errors.csv) include timing checks.

The original ParticleGAN prediction was closer than the four clinical measures for **25 of 33 people**. Mean squared error was 27% lower. It stayed lower [after removing any one person](former/omissions.csv) and improved with [more training examples](former/curves.csv). But the clinical baseline itself did worse than using initial FEV1 alone. Across [5,000 resamples of people](former/scan_uncertainty.csv), the 95% range for the reduction in absolute error was **−1.5 to +13.5** against the four measures and **−2.6 to +4.5** against simple RNA. Both include no improvement.

## Could we get the same result by accident?

* **Real diagnoses mattered here.** We trained the same model on 199 ways of shuffling who had COPD. None matched the original improvement in mean squared error over clinical measures. Simple RNA also did well with real labels. Only 2.3% of all 41,160 allowed assignments matched or beat its improvement. These checks [keep group sizes fixed](former/labels.csv) but can’t rule out differences such as smoking history.
* **ParticleGAN had no reliable edge.** Its extra reduction in squared error over the best measured score was 3.5% of the clinical baseline. Counting the original, 37 of 200 assignments did at least that well. With [12 new ways of splitting the same training people](former/splits.csv), ParticleGAN beat clinical measures on both errors 12 times. It beat all three measured RNA alternatives on both errors **once**. [All 1,168 distinct fits](former/label_fits.json) completed.
* **Time since quitting mattered.** In [102 out of 112 pairs](former/scan_training.csv), counting ties as half, the participant with COPD quit more recently. We could make only [three independent pairs](former/adjusted/overlap.csv) within a year of each other. After removing the relationship with quit time inside each training fold, the model still helped a little when we held out one person at a time. When we held out a whole third of the sample processing period, error was **37.7 vs 36.7** with clinical information alone.
* **Other people can differ.** Transferring the clinical equation trained in former smokers to [16 current smokers with COPD](former/transfer.csv) made the average error worse with RNA, **53.5 vs 44.8**. Separate [quitting studies](former/adjusted/exposure.csv) were too small to settle the question.

## Would this change which drug we study?

**No.** Our first question was whether the result in [ten groups](BREATHING.md) held in individual people. Both [tests of current lung function](former/breathing.csv) were uncertain. The average rank correlation within sexes was 0.31 (95% range −0.01 to 0.57) for 57 people with airway samples and 0.18 (−0.02 to 0.36) for 111 with whole-lung samples. We used an airway model excluding the test study for the first and the original airway model for the second.

In two earlier inhaler studies we asked whether gene activity moved toward the comparison group without COPD. After adjustment for quitting history, [fluticasone showed a shift](former/adjusted/trials.csv) in the six-month comparison (37 vs 16 people). Adding budesonide to formoterol was unclear overall (16 vs 20). A favorable result in ten former smokers per group didn’t resolve the full comparison. These studies do not show that changing this score slows loss.

**What would change our decision?** Test the frozen scores against repeated lung measurements in another group with known quit dates. Keep simple RNA and clinical baselines. To pick a medicine we also need evidence that people on treatment lose less function or feel better, with acceptable harms.

<details>
<summary>Plans, checks and reproduction</summary>

The [initial plan](FORMER_PLAN.md), [prediction follow-up](FORMER_DECLINE_PLAN.md), [processing dates](FORMER_TIME_PLAN.md), [quitting history](FORMER_QUIT_PLAN.md) and [label checks](FORMER_LABEL_PLAN.md) document what was known at each stage. The [prediction comparison](former/forecast_decision.csv) met its first point-estimate rule. The [later split test](former/label_decision.csv) did not support a preference for ParticleGAN. Neither the [original treatment rule](former/decision.csv) nor the [adjusted one](former/adjusted/diagnostic.csv) passed. The [association](former/adjusted/loss.csv) per standard deviation of RNA score was 25.4 mL per year faster loss (95% interval 12.8 to 37.9), 16.0 (0.8 to 31.2) after accounting for quit time in training and 13.1 (−5.3 to 31.5) after also accounting for lifetime exposure. These intervals ignore the choice of question. See the [processing checks](former/scan_errors.csv), [further noise checks](former/randomized.csv), [scaling](former/scales.csv) and [full set of runs](former/experiments.csv).

Run from this directory in the [pinned environment](RELEASE.md). The first two checks need only this repository.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
export PYTHONPATH=..:../trial_effects
python -B -m unittest test_former
python -B former_chart.py --check
```

For a full replay use [the lung inputs](LUNG.md) in `INPUT`, [airway data and cache](AIRWAY.md#reproduce) in `DATA`, `TRAIN`, `DISARM`, and the [cessation datasets](../cessation/README.md) in `DATA`. Use a private cache outside the repository for array headers and training files. The single worker below can be replaced by one worker per partition using zero-based index and count. The last two training commands can take hours on one CPU.

```sh
work="$(mktemp -d)"
python -B former_score.py "$DATA" "$DISARM" "$INPUT" "$INPUT" --check
python -B former_later.py "$DATA" "$DISARM" --check
python -B former_headers.py "$DATA" "$work"
python -B former_time.py "$DATA" "$DISARM" "$work" --check
for seed in 22 251
do
  python -B former_adjust.py "$TRAIN" "$DATA" --seed "$seed" --check
done
python -B former_adjust.py "$TRAIN" "$DATA" --lock --check
python -B former_quit.py "$DATA" "$DISARM" "$work" --check
python -B former_labels.py "$TRAIN" "$work/train" --worker 0 1
python -B former_labels.py "$TRAIN" "$work/train" --check
python -B former_chance.py "$TRAIN" "$DATA" "$DISARM" --check
```

</details>

[Back to the COPD search](../../../README.md)
