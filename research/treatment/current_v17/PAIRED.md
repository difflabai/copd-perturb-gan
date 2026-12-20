# Would a model that predicts both donors have picked a better drug?

**The paired model missed all eight drugs that raised growth in both airway donors.** It also missed all 35 low-growth warnings on a separate list. Each list had 20 places.

![The paired model ordered 57% of higher-growth pairs correctly but found none in its 20 picks. The starting model found one.](../../../docs/paired-models.svg)

Eight of 691 drugs had higher readings in both donors. We ranked compounds by their weaker predicted result and kept five from each of four groups. **The first real match placed 12th in its group.** Even though a random list would average just 0.23 matches, the simple starting model found one. The paired model found none. Across different training sizes and comparisons, metolazone and rabeprazole were the only two matches ever selected. The test used more drug than our estimates of free blood levels for either. We would not advance either on these results.

The model ordered 56.7% of the 1,343 different-family pairs correctly (95% range 37.7–74.3%). Its advantage over the starting model ranged from −6.7 to +21.0 percentage points. With a quarter, half and all of the training families it found 1, 1 and 0 matches. Each of the eight matches was from a different chemical family. Five resamples lacked an eligible comparison.

[Higher growth results](paired/signals_summary.csv) · [Picks, donor readings and exposure](paired/signals_result.csv.gz) · [Breakdown by group](paired/signals_groups.csv)

**Next test.** Use a real first donor reading to ask whether growth repeats in another donor. Even a repeat would still need a test of airway function after smoking injury.

## Can it flag a problem before we get excited?

Our first question was whether 20 lab checks could catch unusually low readings. Two four-day airway growth scores at 5 µM, one per donor. Flag a score below −1.96 in either donor. We also test the opposite extreme, above 1.96 in both donors. An increased laboratory signal cannot show airway repair or symptom benefit. We counted a compound once even if it gave two warnings. A low value deserves investigation. It cannot by itself establish toxicity.

| What we measured | Result |
| --- | ---: |
| Compounds from 365 families | 691 |
| Warnings from 32 families | 35 |
| Eligible pairs with exactly one warning | 5,443 |
| Correctly ordered by paired ParticleGAN | 53.6% (45.0–62.1%) |
| Warnings expected from 20 random choices | 1.01 |
| Warnings found in 20 by paired ParticleGAN | **0** |
| Same test without the generated disease profile inputs | 1 |
| Without any CellGemma inputs | 0 |
| Starting model alone | 1 |
| Direct training to minimize squared error | 0 |
| [Earlier ParticleGAN search](CONTROLLERS.md) | 0 |

With a quarter, half and all of the training families, warning accuracy was 50.8% → 58.4% → 53.6%. Warnings in 20 went 3 → 1 → 0. The two individual full-data runs ordered 54.0%, 52.8% of pairs correctly. The paired model’s change in order relative to its starting model ranged from −6.0 to +12.3 percentage points. At 100 updates it found 0 warnings and one higher-growth result. We kept the planned 400 updates for the comparison.

Two of the 20 warning picks fell within the lower estimate of free blood exposure. Eight exceeded our estimate and ten lacked a product match. An assay at 5 µM can be useful for finding a problem but cannot set a human dose.

## What we learned about ParticleGAN

Both the [earlier search](CONTROLLER_PLAN.md) and this test use the same 16 input scores, including CellGemma predictions from the ParticleGAN 0.19.0 Unified v21 profile. The earlier model proposed weights. This time we used the release’s [paired example](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/examples/e22_routed_paired.py) to learn a correction to a simple linear prediction of **both lab readings for the same drug**. We also trained directly on prediction error using the same model size and budget. A separate model started without the linear predictions. We left entire chemical families out, used other training families to check proposed changes and used only fitting rows for the initial model. The comparison labelled “Ridge with guard” also fits those extra families.

* **Does the fitting code work on a known answer?** On 128 unseen artificial inputs it reduced error to 8.2% and 8.5% of the zero baseline. Shuffling the target rows gave about 110% and 112%. All 64 paired runs reported gradients on all 16 particles at every update and 1,260 total accepted moves. The 24 squared-error runs bring this to 88 fits. They add no independent biological measurements.
* **How close were the two lab predictions?** The model’s root mean squared error was 0.632. Predicting the middle of the training ranks scored 0.580. Lower is better. These units are percentiles rescaled to [−1, 1]. A good order need not give accurate lab values.
* **Can we credit the new step?** No. The comparison needed a reliable improvement in order and two additional warnings in 20. The 95% ranges use 10,000 resamples of whole families within each held group, with predictions fixed. We compare different families in the same group and give ties half credit. The pairs share drugs. The intervals omit fitting uncertainty. We already knew the earlier results and used these data to develop the methods. A new assay would have to confirm a gain.

## Check the numbers

20 December 2026 · [Rules before fitting](https://github.com/difflabai/copd-perturb-gan/blob/ff2e2918845358dca20229649517494a086f0c5d/research/treatment/current_v17/PAIRED_PLAN.md) · [Predictions before scoring](https://github.com/difflabai/copd-perturb-gan/tree/14d049616558af93fb30fe1797660f5a907909b6/research/treatment/current_v17/paired) · [Warning scores](paired/warnings_summary.csv) · [20 choices per method and exposure checks](paired/warnings_result.csv.gz) · [Group counts](paired/warnings_groups.csv) · [Decision](paired/warnings_decision.json) · [Paired errors](paired/errors.csv) · [Training](paired/training.csv) · [Known answer and shuffle](paired/synthetic.json)

Use the [warning study setup](WARNINGS.md) here and point PG at the [ParticleGAN v0.19.0 checkout](https://github.com/HyperGAN/ParticleGAN/tree/v0.19.0). The package and example file are checked separately. The second command reads the saved fits. Add `--refit` to verify all 88 by training again.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B paired_check.py --check
python -B paired_fit.py --check
python -B paired_eval.py --check
python -B paired_chart.py --check
python -B -m unittest test_paired
```
