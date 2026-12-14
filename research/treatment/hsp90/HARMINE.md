# The neuronal models singled out harmine. The follow-up failed.

**Drop this airway lead.** The three trained tau and viability networks put harmine eighth of 260 drugs for an airway RNA test. It was the only hit at both original concentrations. It missed both additional concentrations. The signal did not transfer consistently to another bronchial study.

[Decision rule before the extra comparisons](HARMINE_PLAN.md) · [Ranking in every model](rank.csv) · [Prediction controls](pretraining.csv) · [All exposure comparisons](dose_comparison.csv)

## What the trained representations contributed

We used the second hidden layer of [three existing networks](https://github.com/difflabai/alz-perturb-gan/tree/71abc2b/paper_watch/drug_screen). Their input is chemical structure. They learned from neuronal measurements. The averaged similarity from those representations supported a new 978-gene forecast learned from measured drug responses in **A549**. This is transfer from a neuronal task to a lung cell line. No neuronal outcome was used as a lung endpoint.

* Only this representation on its own captured harmine in ten choices. The linked model with a ParticleGAN cell state ranked it 41st, with measured state 43rd, ChemBERTa 101st and fingerprints 201st. Neither seed of the learned 16-preference rule included it. Across 31 lists there were 88 distinct drugs. Highlighting one method after inspecting the outcomes is subject to selection bias.
* Individual neuronal networks gave ranks 6, 8 and 37. Among 100 ensembles of the same randomly initialized networks, the median rank was 155.5 and best was 15. The representation learned something that affected this particular choice. **49/100** random ensembles found at least as many 10 µM hits. **19/100** had mean squared prediction error as low or lower. There is no general win here. [Recompute the controls](network_check.py)

## The signal depended on concentration and study

Higher scores mean greater opposition to an IL-13 response. The original threshold was 0.06053, with full precision in [predictions.csv](predictions.csv). Both additional concentrations came from the **same** LINCS series. The result failed without changing any threshold. The [additional test](extra_yield.csv) retains every missing slot.

| A549 concentration | IL-13 opposition | Omit one of eight people | Airway basal COPD opposition | Independent bronchial IL-13 opposition | Percentile in second comparison |
|---|---:|---:|---:|---:|---:|
| 0.370 µM, new | +0.017 | +0.009 to +0.024 | +0.001 | −0.002 | 41 |
| 1.111 µM | +0.083 | +0.072 to +0.088 | −0.063 | +0.024 | 65 |
| 3.333 µM, new | +0.054 | +0.042 to +0.064 | −0.053 | −0.016 | 39 |
| 10 µM | +0.114 | +0.105 to +0.119 | −0.096 | −0.020 | 32 |

The four [smoking-stratum comparisons](BACKGROUND.md) were positive at each concentration. That did not compensate for the failures above. The independent target was the [GSE4804 primary bronchial IL-13 response](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE4804), **not** an independent administration of harmine. The study used three arrays and different dye orientations. We used the deposited log ratio formula, including the reversed dye assignment on the third array. A prose example gives the opposite convention. The challenge directions had cosine +0.453 across 613 shared landmarks, and the [three available marker averages](bronchial_check.csv) were positive. No harmine result remained positive after every array omission. Technical or biological independence of the three human sources could not be established.

## Plausibility in people

The harmine plus placebo condition in a [controlled study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11770821/) had 29 evaluable participants. After oromucosal administration, mean plasma peak harmine was 33.5 ng/mL and mean half-life 1.5 hours. The [parent-mass calculation](harmine_exposure.csv) gives a total peak near 0.158 µM. The original positives were roughly 7 and 63 times that total peak. A nominal 24-hour concentration is not interchangeable with a transient plasma peak. No free airway exposure or convincing growth margin is available here. A separate [oral phase 1 study](https://pubmed.ncbi.nlm.nih.gov/39301926/) reported dose-dependent nausea, vomiting and drowsiness. Nothing in these assays shows improved clearance or clinical benefit.
