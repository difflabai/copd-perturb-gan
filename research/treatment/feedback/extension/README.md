# Do the generated profiles help on different chemical families?

**No consistent advantage.** The clearest warning reduction from the [original study](../README.md) came from choosing chidamide less often. On the 41 additional bone compounds, including generated profiles led to **more warnings and fewer hits under all three sampling rules**. The airway and neuronal results offer no robust reason to change the screening rule either.

## How we checked

These 194 additional compound–study entries are the other part of the same historical collection. We already knew their outcomes. None shares a chemical family with the 225 original entries. Some have relatives in earlier training data. The 419 entries can include the same parent in different studies. This checks whether an observation travels across compounds. It cannot establish prospective performance.

We [removed](refit.py) from RNA training every family linked to any of the 419 entries, including all assay relatives across projects. This left [830 of 1,054 airway, 322 of 410 bone and 278 of 384 neuronal RNA examples](retraining.csv). We refit the RNA predictors and recalculated the inputs for the source and target studies. We reused ParticleGAN 0.18.0 cell profiles with the ALZ Unified v17 formulation, CellGemma E4B vectors, chemistry and three trained assay networks. We also analyzed the subset without relatives in the neuronal training panel. Unknown pretraining overlap remains.

We separately applied the original winning **16 preferences** from the generator to the new inputs. The winning settings did not change. In the comparison below we instead repeated the inexpensive search 1,024 times with and without the two inputs derived from generated cells, recalculating model disagreement each time. The repetitions measure sensitivity to starting preferences. They add no donors or experiments. The [protocol](PROTOCOL.md) and [locked nominations](https://github.com/difflabai/copd-perturb-gan/commit/97d2b15) precede this join to later results.

## Change in hits / warnings among five

Each entry is the mean with generated inputs minus the mean without them. More hits and fewer warnings are favorable. The matched Gaussian sampler was the main comparison. The last column excludes families used to train the neuronal networks.

| Additional screen | Hits and warnings in pool | Matched Gaussian | Fresh uniform | Elite mean | Gaussian outside neuronal training |
|---|---|---:|---:|---:|---:|
| Airway | 6 and 0 of 51 | −0.097 / 0 | +0.023 / 0 | −0.054 / 0 | −0.014 / 0 in 22 |
| [Bone](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/extension/README.md) | 18 and 8 of 41 | −0.043 / +0.050 | −0.033 / +0.032 | −0.295 / +0.083 | −0.082 / +0.015 in 23 |
| [Neurons and glia](https://github.com/difflabai/alz-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/extension/README.md) | 6 and 15 of 102 | +0.013 / −0.068 | +0.008 / −0.055 | −0.008 / −0.088 | +0.011 / −0.058 in 42 |

## Airway

At 5 µM, the [four-day assay](https://pubmed.ncbi.nlm.nih.gov/40065746/) had six Z scores above 1.96 and none below −1.96 among the 51. A zero warning difference is uninformative. Among five slots, the early measurement alone found four hits, each transferred primary rule found three, each game configuration found one and the fixed linked RNA rule found none. The matched Gaussian mean with generated profiles was 1.524. Zeroing each family’s hit credit in turn without refilling gave a change of −0.097 to −0.036. Outside neuronal training, PP1 was the only hit. The initial measurement and both primary rules recovered it.

Primary PRISM growth was available for 29 of 51. Within those 29 the matched change was −0.075 airway hits and +0.018 low-growth flags per five. Eight of 51 had secondary coverage at 2.5 µM. Cancer-line growth cannot tell us whether the airway barrier, mucus transport or breathing improved. **Retain the early airway measurement.** The separate [exposure check](../../reach/README.md) asks whether the tested concentrations were plausible.

[Input hashes](lock.json) · [Assay IDs](index.csv) · [All choices](choices.csv.gz) · [Results](scores.csv) · [Contributions](selections.csv.gz) · [Paired changes](effects.csv) · [Reproduction](../REPLAY.md)

The [primary PRISM map](mapping.csv) spans 2.36–2.63 µM. We used the median log₂ response across at least 100 identity-verified lines and flagged back-transformed values under 0.80 of vehicle. [Secondary matches](secondary_links.csv) follow the [dose analysis](../../mechanisms/DOSE.md). In [growth.csv](growth.csv) empty means missing. Columns ending in `_usable` give observed counts separately from `_low` in the results. Independent coverage restrictions change which compounds can be selected.
