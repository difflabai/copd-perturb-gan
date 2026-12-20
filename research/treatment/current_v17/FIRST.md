# Do airway signals survive buying fresh material?

**Give the model the first donor’s result and it finds all eight higher readings in donor two.** The first donor alone chose the same 20 compounds. Of the top three with fresh material, only leflunomide repeated. The form tested is rarely detected in blood.

![The first donor and ParticleGAN each picked eight high readings. Without the first reading, ParticleGAN got zero.](../../../docs/first-reading.svg)

**All eight higher readings were visible in the first donor.** When we withheld that measurement, the same search missed all eight. With it, ParticleGAN retained the first reading in every group. Seven of its 20 choices were above the estimated free blood limit and 12 were unmatched or unresolved. Procainamide was within the lower estimate. It missed the growth target.

## Where the apparent win breaks

[We recovered the missing luteolin comparison and checked how much drug may have reached the cells.](AREA.md)

Of nine compounds checked again with a fresh supply, four gave higher growth and two also increased cluster size. The original first-donor ranking and ParticleGAN both chose dyclonine, chlorothiazide and leflunomide among those nine. **One of three repeated** against 1.33 expected by chance. The other two have no reported cluster test. This was a concentration series using some of the original donors. The nine had already attracted attention in the first experiment.

| Compound | Fresh supply | What matters for COPD |
| --- | --- | --- |
| Leflunomide | Higher growth and larger clusters | The [tested parent is rarely detectable in plasma](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e85c4eed-794c-409b-aed5-3c857b14b1fb). Levels of the active metabolite answer a different question. The label also warns about serious lung disease. |
| Abacavir sulfate | Both, but missed our first three | The [salt and exposure calculation](../second_donor/EXPOSURE.md) depends on how the concentration was expressed. [Detection in human lung samples](https://pmc.ncbi.nlm.nih.gov/articles/PMC2861507/) does not establish a sustained match. The [label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e3961e38-20d5-4014-a9d5-1ab13611abb9) warns about potentially fatal hypersensitivity. |
| Nabumetone and rabeprazole | Higher growth only | We found no clear increase in cluster size. |

Growth is a signal from a reporter. A larger cluster alone cannot establish repair. A result that could change our decision would show improved mucus transport and an intact barrier in independently sampled, smoking-injured airways at a plausible exposure. The study did not measure easier breathing or slower loss of lung function.

[All repurchase choices](first/followup_picks.csv.gz) · [Repurchase counts](first/followup.csv) · [All 15 fresh supplies in the broader library](../second_donor/all_signals.csv)

**Could this flag lower growth?** Reversing the scores picked 18 of 29 readings below −1.96 in the second donor. Direct ranking also found 18. Neither caught the two new warnings, lamivudine and moxonidine.

## Can a model tell us which twenty to check?

We ranked the growth signal from the first donor, then checked for a reading above 1.96 standard deviations in the second. The [airway study](https://doi.org/10.1242/jcs.263487) measured the same nominal 5 µM concentration after four days. Donor order is an analysis choice. The nine fresh-supply tests are a selected subset of this 691-compound panel. The [full source library](../second_donor/README.md) has additional compounds.

We used 691 compounds from 365 chemical families. Of those compounds, 9 met the first threshold and 8 met the second. 8 met both. Each rule chose five compounds in each of four groups. The chart counts the second result regardless of the first. The primary comparison has a known outcome for every compound. We already knew earlier results on this panel when we designed the study.

| Method | Found in 20 |
| --- | ---: |
| Random choices, expected | 0.23 |
| First reading alone | 8 |
| Simple regression using first information | 8 |
| ParticleGAN | 8 |
| Starting winner | 8 |
| Random mixtures | 8 |
| Small changes to starting mixtures | 8 |
| Always use the ParticleGAN proposal | 8 |
| ParticleGAN without the first information | 0 |
| ParticleGAN without the generated profile | 8 |
| ParticleGAN without CellGemma | 8 |
| ParticleGAN with only first information | 8 |

ParticleGAN found 1, 3, 0 and 4 in the four groups. Of its 20 picks, 20 matched the first score, 20 matched the simple regression and 20 matched the starting rule. When we swapped the donors, ParticleGAN found 8 of 9 in 20. The reverse test shares observations with the original.

### Does more data help?

With a quarter, half and all training families, ParticleGAN got 8, 8 and 8 in 20. It put a hit ahead of a miss 100%, 99.85% and 99.96% of the time in comparisons within each group across different families. Mean within-group rank correlation with the continuous result was 0.54. One group contained no positives. Two resamples had no eligible comparison for the ordering measure and were omitted from that interval. The first reading already separated every positive and negative pair from different families. In one quarter-data split there were no training pairs, so both search seeds fell back to the first score and count as unfitted. The other 62 runs finished.

On the full training splits the 95% range for correct ordering was 99.78–100%. Against the first score the difference ranged from −0.22 to 0 percentage points and the gain in 20 ranged from 0 to 0 hits. We resampled whole chemical families within group 10,000 times, keeping scores fixed and choosing five again. Repeated copies count toward the budget. These ranges omit variation from refitting and cannot measure uncertainty across patients.

### What did ParticleGAN learn?

The [paired comparison](PAIRED.md) tried to anticipate both measurements. We now give the first reading of each held compound to every rule that uses it. No other compound from that family can enter training. Inputs trained using later outcomes are estimated for training rows by withholding a whole group, then fit again on all training data to predict the test group. We checked that changing the hidden second outcomes leaves the entire input table unchanged.

* The simple model uses logistic regression on the clipped growth score. The first six inputs include direct readings, this regression and estimates from nearby first results. The other ten come from chemistry, images, gene measurements, two cell counts and four CellGemma estimates. One of these uses the ParticleGAN-generated profile. The [exact definitions](FIRST_PLAN.md) distinguish observed values from model scores. Removing that profile keeps the generator that learns weights.
* We ranked 64 mixtures of these 16 inputs on training pairs. ParticleGAN 0.19.0 Unified v21 trained on the best 24 for 1,200 steps and proposed 24 new mixtures for each seed. A proposal beat the best starter in 0 of eight full-data fits. We kept the better weights and averaged across seeds 22 and 251. The two seeds found 8 and 8 in 20 separately. Ties follow the full structure key.
* To credit a gain we required two extra hits, both seeds ahead and the lower bound for ordering above zero. We required this against the first reading and simple regression for practical value, then against the starter, random mixtures and local search for search credit. [Neither standard was met](first/decision.json). The whole experiment is about predicting higher growth.

[All observations](first/observations.csv.gz) · [All picks](first/selected.csv.gz) · [Results and intervals](first/summary.csv) · [Each group](first/groups.csv) · [Weights](first/weights.csv) · [Training record](first/training.csv)

## Reproduce the check

20 December 2026 · [Study design](https://github.com/difflabai/copd-perturb-gan/commit/155c271973018787ba33f30aa32466840a97656d) · [Input records](https://github.com/difflabai/copd-perturb-gan/commit/1066c5f1292df38fcfcc0b4fe33841e6975b0ba7) · [Rankings before scoring](https://github.com/difflabai/copd-perturb-gan/commit/af267c062bcb8c81d398499e061a0f73b55f8ca0) · [Measured results](https://github.com/difflabai/copd-perturb-gan/commit/6f98ffc5315e91adf552ba8f3cfb28377b3fc045)

Use the [same environment](WARNINGS.md) as the earlier study. Set LUNG, BONE and NEURON to the COPD, osteoporosis and Alzheimer’s checkouts, respectively, and PG to [ParticleGAN v0.19.0](https://github.com/HyperGAN/ParticleGAN/tree/v0.19.0). Run in this folder. Add `--refit` to the fit command to verify the stored proposals by training again.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B first_read.py --check
python -B first_fit.py --check
python -B first_eval.py --check
python -B first_chart.py --check
python -B -m unittest test_first
```
