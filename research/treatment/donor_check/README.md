# Did any COPD result hold at both six and 24 hours?

**Two drugs cleared the target at six hours. Both missed at 24 hours.** Another lab tested 25 medicines in the same lung cell line. Vorinostat and nadolol were the two early hits. Neither result held up at the same level a day after treatment began.

![Vorinostat and nadolol passed at six hours only. Lansoprazole and quetiapine passed at 24 hours only. Primidone missed both times.](../../../docs/donors.svg)

Five examples at the same concentration in both labs. A “yes” means the change in gene activity passed our cutoff. Only primidone was within our earlier estimate of free drug in blood among these five.

[Check each level](levels.csv) · [Results by donor group](profiles.csv) · [Controls](controls.csv) · [Original decisions](../parent_levels/README.md) · [Reproduce](REPLAY.md)

## What changed?

**19 of the 25** lacked enough data in the original comparison. Only three of the 25 were tested within our earlier lower estimate of free drug in blood. Amoxapine, isoniazid and primidone all missed at six hours. Of those, only primidone was an unresolved medicine. Another [blood study](../source_check/README.md) places amoxapine below this level.

We matched by name to [a separate six-hour study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119291). Of 38 matching names at positive levels, 25 had A549 results. Four of the 25 lacked a nearby 24-hour comparison. Nine of the remaining 21 had the very same concentration. The original cutoff is 0.06204. A positive number means the drug moved gene activity away from our airway pattern.

| Medicine | Lab level in µM | Six hours | 24 hours at the same level |
| --- | ---: | ---: | ---: |
| Vorinostat | 1 | **0.065** | −0.023 |
| Nadolol | 10 | **0.064** | −0.032 |
| Lansoprazole | 10 | 0.025 | **0.090** |
| Quetiapine | 10 | 0.039 | **0.081** |
| Primidone | 10 | 0.045 | −0.010 |

Vorinostat moved all seven other cancer lines in the same direction. Three also cleared the cutoff. The earlier growth check raised a warning. Nadolol was about 20 times our free blood estimate. Its score fell just below the cutoff with a different adjustment for variation between genes. Neither hit survived comparison with the other drug wells. That final check is exploratory and other drugs can change the same genes. Even one of 12 wells without drug cleared the cutoff compared with the other controls.

**A separate blood test** covered 49 medicines in three donors. None passed in all three. Looking at all 121 test compounds with three donors identified one outside our list, proscillaridin A. That drug also shifted the bone score and the myeloid share was low in all three donors. A result in blood cannot show an airway effect. [Wider comparison](layout.csv) · [Bone check](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/donor_check/other_summary.csv)

**The useful next step** remains a second measurement in the right lung cells. None of the 27 [planned comparisons](../missing_levels/README.md) had even one nearby level in the new A549 experiment within a factor of two. The earlier MEK results still need a direct test of airway function and cell health. This archive did not settle them.

## Did ParticleGAN help choose medicines?

Of 18 medicines all models could rank, the first ten from ParticleGAN included one of the two early hits. Regression found both. No top ten contained a medicine that cleared the target in this line within the earlier lower blood estimate. We found no reliable advantage here.

We used the [existing ParticleGAN 0.18.1 and CellGemma rankings](../repurpose/PROTOCOL.md). One use of ParticleGAN makes a second gene pattern from the original data. Another proposes combinations of model scores. The table tests rankings against what the outside lab actually measured. No generated sample counts as a donor.

All methods ranked the same 18 medicines at the lowest positive level offered, selected before checking the result. Of 38 names, 18 lacked A549 cells at that level and two had no complete set of predictions. A hit here means clearing the gene threshold in one cell line at the tested level, even if it is too high. The overlap column counts picks shared with regression. Higher rank agreement is better. A difference interval spanning zero leaves the order uncertain.

| Method | Hits in first 10 | Overlap | Rank agreement | 95% range for difference vs regression |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 1 | 6 | -0.04 | -0.67 to +0.45 |
| ParticleGAN repeat | 1 | 7 | 0.10 | -0.40 to +0.34 |
| Regression | 2 | 10 | 0.09 | +0.00 to +0.00 |
| Regression without ParticleGAN | 2 | 10 | 0.09 | -0.14 to +0.11 |
| Other cells | 1 | 8 | 0.09 | -0.54 to +0.40 |
| CellGemma drug | 2 | 7 | -0.24 | -0.91 to +0.26 |
| CellGemma measured | 1 | 5 | -0.09 | -0.67 to +0.45 |
| CellGemma generated | 1 | 6 | -0.17 | -0.73 to +0.39 |
| Fingerprint | 1 | 6 | -0.34 | -1.08 to +0.39 |

Spearman correlation uses the median direct score. Each of 2,000 paired resamples drew whole chemical families with replacement. These small panels test agreement in a different setting. They do not estimate the chance of clinical success. [Results and intervals](models.csv) · [Members and omissions](comparison_set.csv) · [All rankings](order.csv.gz)

## What counted?

We [fixed the rules](PLAN.md) and [sealed the rankings](PREDICTIONS.sha256) before scoring the new profiles. These are secondary analyses of existing public data. We kept the old cutoff and compared only measured genes shared by the experiments. The score is the negative correlation of the drug change with the earlier gene pattern. Cell loss, stress, cell composition and assay differences can all change it. The original two concentrations, cell type, 24-hour duration, growth check and exposure requirements still apply to the [main search](../../../README.md).

* [GSE119291](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119291) used name links, including a check after removing a final salt label. We could not verify the chemical structure from those names. We omitted nominal zeros. Each treated well is compared with its own batch’s vehicle. A549 is one line. The neural analysis required at least eight control lines. Repeated phases count once per line. [Plate checks](positions.csv) were exploratory.
* [OP3](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945) used full recorded parent structures. We summed raw counts by well within each donor. The comparison used the same library’s vehicle and at least 20 cells in each well. We also checked other cell labels, T cells, 50 cells per well and pooled controls. Each donor counts once. [All test compounds](layout.csv) are an exploratory comparison after seeing the planned results.
* [Original lab comparisons](levels.csv) use a measured concentration within a factor of two. The comparison with [planned levels](proposed.csv) allows 1.25-fold and twofold windows and requires distinct readings. No complete pair emerged. We never combined a reading from a different hour, tissue or donor group with the original test.

[Design details](DETAILS.md) · [Coverage](coverage.csv) · [Recorded drugs and exclusions](screened.csv.gz) · [Controls by batch](paired_controls.csv.gz) · [Methods and replay](REPLAY.md)
