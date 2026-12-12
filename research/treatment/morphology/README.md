# Two growth hits in the shortlist, both at the other concentration

**Keep PP1 as a growth-assay control. Keep quercetin as the functional comparator.** Combining image and chemistry kernels improved the average ranking over the chemical kernel, yet missed every selected intervention. It never beat both chemical rules. A growth response does not demonstrate restoration of an injured epithelium, better breathing or slower loss of lung function.

[Original screen](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) · [ENZO study and model outputs](../airway/README.md) · [Barrier reconstruction](../basal/function/README.md)

## What an actual five-choice budget bought

We matched 62 of 115 eligible chemicals to independent JUMP profiles. Thirty-seven matched the full recorded key and 25 matched a unique connectivity. Eleven of 62 exceeded a luminescence Z of 1.96 at one or both concentrations. The endpoint for each slot requires the **selected concentration** to clear 1.96. Outcomes were already known. Training excludes each compound's structural family. CellGemma uses the existing blank-adjusted inference with either measured contrasts or the current ParticleGAN 0.18.0 Unified v17 reference. It sees no training growth labels. The image and chemistry methods use growth measurements on other families.

| Rule | Hits in five | Average precision for either concentration |
| --- | --- | ---: |
| Three chemical neighbors | PD-98059 at 0.5 µM | 0.301 |
| Three image neighbors | Resveratrol at 5 µM | 0.300 |
| Chemical kernel | 0 | 0.178 |
| Image kernel | 0 | 0.312 |
| Equal mixture | 0 | 0.270 |
| Image response length | 0 | 0.127 |
| Training mean | 0 | 0.114 |
| CellGemma with measured contrasts | PP1 at 5 µM | 0.188 |
| CellGemma with ParticleGAN | 0 | 0.229 |

None of these primary lists selected growth suppression below −1.96. The mixture's average precision gain of 0.092 over the chemical kernel had a paired 95% family bootstrap interval from +0.012 to +0.304. Against three chemical neighbors the gain was −0.031, interval −0.244 to +0.236. All intervals condition on fixed predictions. In 8 of 10,000 draws there was no positive. The [ordered selections](slots.csv) show which choices missed because of concentration.

| Mixture choice | Selected concentration in µM | Measured Z there | Z at other concentration |
| --- | ---: | ---: | ---: |
| SB-202190 | 5 | +0.09 | +0.99 |
| SB-203580 | 0.5 | +0.84 | +0.03 |
| PP2 | 0.5 | −0.46 | +0.52 |
| PP1 | 0.5 | +1.36 | +2.58 |
| Indirubin-3′-monooxime | 0.5 | −0.09 | +2.48 |

Picking both exposures after viewing these values would spend a different budget. Only CellGemma with measured contrasts selected PP1 at its working exposure. It scored two of five on both the exact-key subset (37 compounds) and the seven-center subset (38), adding tyrphostin AG 1295, one of the [previously visible names](../airway/PROTOCOL.md). These restricted comparisons overlap and cannot validate the choice independently.

## Why a higher average score is insufficient

At a quarter, half and all eligible training families the mixture averaged 0.30, 0.15 and zero hits in five. Mean absolute error for the larger Z improved from 0.994 to 0.960 to 0.905. Omitting the closest neighbor or refitting either restricted pool still produced no hits. Genistein ranked 36th, apigenin 50th and quercetin 58th by the mixture. All three were in one withheld family and all three lacked two usable wells after restricting the contributing centers. Quercetin missed both growth cutoffs. The separate barrier measurement in COPD donors changes its value as a comparator.

## Audit and reproduction

[Design](PROTOCOL.md) · [Input coverage](INPUTS.md) · [Family construction and replay](FIT.md) · [Original lists](https://github.com/difflabai/copd-perturb-gan/commit/34221d4) · [Rankings](forecasts.csv) · [Observations](observed.csv) · [All comparisons](performance.csv) · [Errors per output](errors.csv) · [Learning curves](curves.csv) · [Overlap](overlap.csv)

Compute average precision as the mean of precision at each positive rank for readable outcomes. The primary breaks ties by key. The tie-grouped value is separate. Paired intervals resample whole chemical families 10,000 times with seed 12062026. Keep the same ordered forecasts, count a duplicated parent with its multiplicity and drop draws without positives. The intervals omit refitting and do not count imaging wells as donors. Each project records `ap_gain` as mixture minus the named rule.

Replay from this directory after the steps in [FIT.md](FIT.md). The bone project must first run its separate measurement check. Use `--write` only to regenerate outputs and run the project report builder from each repository root.

```sh
python -B assess.py copd "$AIRWAY"
python -B assess.py osteo "$BONE"
python -B assess.py alz "$NEURON"
python -B -m unittest test_models test_assess
```
