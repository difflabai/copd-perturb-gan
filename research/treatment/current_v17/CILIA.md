# Can ParticleGAN recognize maturing airways and help pick a drug level?

**It learned the difference in all 12 donors. We still can’t use it to pick a concentration.** With the same CellGemma predictions, fixing our training improved the count from one to three correct choices out of four. The average change in real cells got the same three. Choosing the lower amount every time got all four.

![The original model gets 4 of 12 donor directions and 1 of 4 drug comparisons. Both fixed models and the measured average get 12 and 3. The lower amount wins all four drug comparisons.](../../../docs/airway-training.svg)

Here, a correct choice means a higher **percentage of cells with many cilia**, the tiny hairs that help move mucus. The higher concentration also disrupted the tissue in all four comparisons. **Zero pairs qualified for the planned test without that damage.** Changing which cells survive can change a percentage. We cannot tell how much mucus moved, whether a damaged airway recovered, or whether a person would breathe more easily.

## Two choices changed

We used the [same healthy nasal cultures](https://pmc.ncbi.nlm.nih.gov/articles/PMC10202488/), [original figure](https://doi.org/10.6084/m9.figshare.22304557) and [archived measurements](../cilia/model/README.md). Each row is one drug tested at two amounts during 21 days of development. Count the four comparisons separately from the people who donated cells.

| Drug | Earlier choice | Fixed choice | Cells with many cilia at lower / higher level |
|---|---|---|---|
| Semagacestat | Higher | **Lower** | 68.5% / 40.0% |
| RO-4929097 | Higher | **Lower** | 62.0% / 24.6% |
| Nirogacestat | Lower | Lower | 60.0% / 26.5% |
| MK-0752 | Higher | Higher | 60.0% / 47.9% |

The corrected model kept missing MK-0752 across the three sizes of the training set, even when we removed one CellGemma seed or one input profile. All 120 sequences hit the generation limit, including 24 blank controls. Only 64 of 96 drug predictions differed from a blank by more than two blanks differed from each other. We decoded the saved outputs again and reproduced the earlier scores before applying the new directions. These are the same forecasts throughout. [Individual choices](transition/choices.csv.gz) · [Scores](transition/scores.csv.gz) · [Input checks](transition/forecast.json)

## What fixed it?

The earlier shared network saw only one cell state in each training step. We now mix the two and give each example its own label. [A known signal](LABELS.md) helped us catch the error. We then held out people and tested whether the gene changes we predicted had the right direction for them. Both ParticleGAN recipes recovered the difference. **Changing training mattered more here than changing recipes.**

We used [basal cells and four-week cultures from the same people](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE137557). Six had end-stage COPD and stopped smoking at least six months before transplant. Six were healthy nonsmokers. Both samples from each person stayed together. We chose genes and fit the eight coordinates and decoder within the training donors each time. Full training used 8 to 11 pairs across four splits. Seeds, cells and repeated training sizes add no people.

| Check | Earlier v17 | Mixed v17 | Mixed v21 | Measured average |
|---|---:|---:|---:|---:|
| Held-out pairs in the expected direction | 4/12 | 12/12 | 12/12 | 12/12 |
| Mean squared error across 23,623 genes, smaller is better | 0.9131 | 0.1442 | 0.1440 | **0.1427** |
| Days in the right order, [3 other donors](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE5264) | 12.1% | 89.1% | 89.1% | **89.7%** |
| Ciliated above basal, [lung atlas](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136831) | 6/13 | 13/13 | 13/13 | 13/13 |
| Ciliated above basal, [second atlas](../cilia/TARGETS.md) | 0/14 | 14/14 | 14/14 | 14/14 |

At 3,000 updates the v21 estimate recovered 99% of the size of the training difference with a direction match of 0.998, where 1 is perfect. On six, eight and all available training pairs the held-out errors were 0.1461, 0.1453 and 0.1440 versus 0.1466, 0.1440 and 0.1427 for the average. On the six COPD pairs alone, the full fit had **higher** error (0.1587 vs 0.1497). On the six controls it had lower error (0.1293 vs 0.1358). On the independent lung atlas the average led by 0.0034 in direction match (paired donor interval 0.0033 to 0.0036). The fixed model **missed all three tests for an advantage**.

[Training by seed](transition/training.csv) · [All methods and subgroups](transition/summary.csv) · [Donors](transition/validation.csv.gz) · [Time course](transition/timeline.csv.gz) · [Decision](transition/decision.json)

## Which measurement would help?

**Keep the physical barrier test.** In [eight COPD donors](https://doi.org/10.1186/s12931-024-02742-0), RNA after 1 µM quercetin moved toward the mature pattern in all eight (mean match 0.131). But [reprocessing the same untreated arrays](../basal/checks/README.md) also shifted four of seven in that direction (mean 0.084), and treatment lined up with plate column. That prevents a clean attribution. The [six-donor barrier measurement](../basal/function/README.md) is more informative. [Human airway samples](../basal/brushing/README.md) are a separate question. [Quercetin and controls](transition/quercetin.csv)

**Check what the RNA score actually measures.** On the [same randomized comparisons](AIRWAY.md), we replaced the COPD reference with the pattern for maturing cells. Positive means closer to that pattern. Brackets show the middle 95% of resampled patient estimates.

| Comparison | Genes | Match to maturation, mixed v21 |
|---|---:|---:|
| Budesonide added to formoterol, airway brushings, 16 vs 20 | 861 | −0.015 [−0.125, +0.059] |
| Fluticasone vs placebo, six-month biopsies, 37 vs 16 | 861 | +0.271 [+0.069, +0.371] |
| Azithromycin vs placebo, sputum, 11 vs 13 | 852 | −0.097 [−0.155, +0.039] |

The budesonide change resembled the pattern in people without COPD (+0.388) much more than it resembled cell maturation. Using all 18,522 shared genes for maturation gave +0.066 [−0.072, +0.129]. The fluticasone finding was similar with a simple average (+0.274 on 861 genes). These are differences in RNA from different sample types. The next useful comparison would measure mucus transport and injury together, ideally in the same donors, with a deficit established before treatment. [All panels and smoking groups](transition/treatment.csv.gz)

## Reproduce

This is a retrospective correction with known outcomes. [Plan](CILIA_PLAN.md) · [Input receipts](transition/inputs.json) · [40 models locked before rescoring](https://github.com/difflabai/copd-perturb-gan/commit/f233d64b11c64896ee6c1726bf838be2c19dbf12) · [Original data preparation](../cilia/README.md) · [Trial inputs and environment](AIRWAY.md)

Run from this folder with ParticleGAN 0.19.0, CPU training, one math thread and the original [CellGemma snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) for decoding. The replay verifies the local basal-cell prompt, batches, hashes and choices directly. It does not require separate historical runs for the other diseases.

```sh
export PYTHONPATH=..:../trial_effects
python -B cilia_fit.py "$SRC" --prepare --check
python -B cilia_fit.py "$SRC" --check
python -B cilia_fit.py "$SRC" --lock --check
python -B cilia_decode.py "$GEMMA" --check
python -B cilia_eval.py "$SRC" "$GEMMA" --check
python -B cilia_trial.py "$SRC" "$DISARM" "$AZ" --check
python -B cilia_chart.py --check
python -B -m unittest test_cilia_mixed
```
