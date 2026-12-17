# Did combining the models help us pick drugs for COPD?

**Two growth signals, both from the same chemical family.** We found no evidence here that either compound helps people breathe.

![Two of five with ParticleGAN, one with measured cells, one with chemical similarity and none with the lung score alone.](../../../docs/drug-readouts.svg)

Nine of 87 compounds increased the growth signal above the cutoff at one or both levels. The [smoking-matched score](../tissue_check/README.md) recognized a treatment response in people. Alone it found **zero** of those nine in its first ten picks. Recognizing a drug response and predicting growth are different jobs.

The combined list chose PD-98059 second and apigenin fourth. At 5 µM their growth scores were 2.39 and 3.23, above the cutoff of 1.96. Neither had a drug RNA profile at exactly 5 µM. The chemistry rule picked PD-98059 at 0.5 µM, where it also cleared the threshold. We recovered its unused 5 µM value directly from the original table.

The two model combinations shared four of five drugs. The ParticleGAN list dropped MC-1293 and added PD-98059. Both hits belong to **one** of the 55 chemical families defined before testing. Average precision across all compounds was 0.246 for this combination and 0.315 for chemical similarity. Their difference ranged from −0.308 to +0.153 in the paired 95% interval. The apparent lead disappears when each chosen level must have an RNA profile within a factor of two. All 87 compounds still have at least one option.

**What changes now?** With ten picks, chemical similarity found four signals and the combination still found two. When we required closer drug levels, each found two in five. We need a different set of compounds and evidence of better airway function.

## How we compared the same compounds

The tissue score compares drug responses with six contrasts that account for smoking history on the same 861 genes used for the lung trial. We counted a four-day growth Z score above 1.96 at the selected level (0.5 or 5 µM) and separately flagged values below −1.96.

We matched drug identities across the [RNA study](../lincs/README.md) and the [CellGemma comparison](../cell_state/README.md). Each method could pick five different compounds from the same 87. The chemical models had to predict each of the 55 chemical families without training on its results. We gave an equal vote to the gene score and to a ranking built from chemistry and Google CellGemma. Only the source of cell profiles changed between the two combinations. One used measured cells, the other [ParticleGAN 0.18.1](../current_v17/RELEASE.md) models fitted separately to the two groups.

These outcomes were already public and familiar from earlier work. The [new plan](https://github.com/difflabai/copd-perturb-gan/commit/4fa382abe006be7b9b8e14490d0cf3184a293363) and [new rankings](https://github.com/difflabai/copd-perturb-gan/commit/34500a98c81e7b8c58fc00c2f0f9cf001773447d) were committed before scoring them together. The results show how each method would have done. A new test on other compounds is needed before changing how we select drugs.

Compare [the two donors in the larger screen](../cell_checks/README.md) and [the separate barrier evidence](../basal/function/README.md).

[Airway growth study](https://doi.org/10.1242/jcs.263487) · [All rankings](rankings.csv.gz) · [First ten picks and measurements](slots.csv.gz) · [Results](results.csv) · [Uncertainty](intervals.csv) · [Reproduce](REPLAY.md)
