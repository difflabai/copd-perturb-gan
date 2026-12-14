# A paired positive control for cell-state models

![Twelve held pairs and three independent comparisons. Separate fits and the empirical mean track the direction with similar error.](transfer.png)

## Draft for a model-development forum

We asked whether an RNA generator could detect a large change in airway cells before using it to score candidate treatments. In our ParticleGAN 0.18.0 Unified v17 setup, the shared conditional fit was as inaccurate on held donors as predicting no change. Training one network per cell state with the same total updates recovered the contrast. The direct mean of the training pairs gave slightly smaller errors.

The mean and separate models got the direction right for all 12 held pairs and in two independent lung datasets. Even one marker, FOXJ1, recovered those signs. Additional analysis in 49 people with COPD did not show a reliable improvement in predicting lung-function loss from these scores.

What training diagnostic would you use to catch a vanishing conditional difference before scoring drugs? We provide the [splits, weights and evaluation code](README.md#reproduction), including [seed-level results](seed_diagnostics.csv) and a [paired synthetic control](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc/research/treatment/current_v17/CONTROL.md).

## Scope

This is a secondary analysis of [GSE137557](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE137557), [GSE5264](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE5264), [GSE136831](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136831) and [the Rustam airway collection](https://cellxgene.cziscience.com/collections/4f30b962-d49b-4624-a233-64f048cf8632). Separate fits were a follow-up to the primary failure. The results apply to this implementation and training regime. Donors, folds, draws and genes are distinct units. The cell-state comparison cannot establish airway repair.
