# What is worth sharing from the three treatment searches?

12 December 2026 · Secondary analyses of public data · Research use

**Lead with a reproducible model check.** For the disease projects, send one narrow question to a research group that can resolve it. No result here supports a new treatment recommendation. Linked messages are drafts. The code, notes and figures are public in the project PRs.

## A short public post

> Can a model recover a biological difference in training and still fail to predict it in other people? In our ParticleGAN 0.18.0 setup, separate models recovered a known synthetic difference that one conditional model largely missed. On donor data, the separate models beat a simple empirical baseline on both distribution fit and group difference in zero of six evaluations. Some cohorts overlap. We released the controls, baseline and results so others can test their own pipeline before using it to rank drugs.
>
> [Figure, numbers and code](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/current_v17/share.md)

For an ML research forum, attach [the figure](https://raw.githubusercontent.com/difflabai/alz-perturb-gan/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/current_v17/transfer.png) and link the note. The result covers our training setup. Other training recipes and independent datasets could behave differently.

## Three questions for researchers

| Audience and material | What is worth checking | What would change the decision |
| --- | --- | --- |
| **COPD airway physiology group** · [Short proposal](https://github.com/difflabai/copd-perturb-gan/blob/9303df8794827f3352bf361ab5e02b7f927f1304/research/treatment/hdac6/share.md) | Compound 21 and ACY-1083 had tubulin EC50 values of 63 and 79 nM in a [bronchial cell line](https://doi.org/10.1021/acs.jmedchem.3c01269). Both a learned model and a neighbor rule retrieved 21. Only ACY-1083 has [primary COPD barrier and transport data](https://doi.org/10.1371/journal.pone.0266310) here. | Independent evidence that the second compound also preserves barrier function and particle transport at comparable active exposure, with viable ciliated cells. |
| **Osteoclast study authors** · [Concentration question](https://github.com/difflabai/osteoporosis-perturb-gan/blob/66acaac09ec82de9854f9c4a9b0c8368b4eeb93b/research/treatment/ffar4/clarification.md) | All five matched pairs showed less erosion with TUG-891. The mean fractional reduction was 39.2%. [Source labels and methods](https://doi.org/10.1038/s41413-023-00312-6) point to 1 nM, 10 nM and 10 µM. The adjusted test was inconclusive. | Confirm the final concentration and how many viable cells contributed. That determines whether a selective receptor explanation is plausible. No fracture outcome is available. |
| **Alzheimer’s replication group** · [Learning curves and note](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/ephx2/share.md) | We reconstructed a 4.24-second-per-day advantage in escape time improvement for EC5026 in [mouse data](https://www.nature.com/articles/s41593-026-02472-0). Ten mice per arm had observations. We examined the slope after seeing the final day. The planned measures missed correction. | Replication with the learning rate fixed in advance, plus retention, swimming speed, missingness and brain target engagement. Faster escape does not establish memory recovery in people. |

## Resolve discrepancies with the data owners first

The clearest assay question is [CNR1 in two binding formats](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/plasma/secondary/share.md). Among 120 matched compounds, seven met a 1 µM cutoff in assay 15916 and none of those seven met it in 3235. Five had both functional results and none met the cutoff. Attach the [comparison figure](https://raw.githubusercontent.com/difflabai/alz-perturb-gan/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/plasma/secondary/cnr1.png). Ask the [original authors](https://doi.org/10.1038/s41467-023-40064-9) how to interpret protocol, units, curve selection and censoring before reusing the labels. This comparison alone cannot show that either assay is wrong.

Other targeted drafts address [quercetin bronchial brushings](https://github.com/difflabai/copd-perturb-gan/blob/9303df8794827f3352bf361ab5e02b7f927f1304/research/treatment/basal/brushing/share.md), [external prediction of FEV1 decline](https://github.com/difflabai/copd-perturb-gan/blob/9303df8794827f3352bf361ab5e02b7f927f1304/research/treatment/decline/share.md), [a bone-density subgroup](https://github.com/difflabai/osteoporosis-perturb-gan/blob/66acaac09ec82de9854f9c4a9b0c8368b4eeb93b/research/treatment/senolytics/clarification.md), [the GENIAL trial](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/genistein/share.md) and [the human drug association list](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/claims/clarification.md). Each stands on its own. Request aggregate confirmation only.

## What to leave out of a treatment announcement

The projects have no new evidence that a person will breathe better, avoid a fracture or retain independence. Genistein illustrates why the distinctions matter. [Purified genistein, urinary exposure and airway growth](https://github.com/difflabai/osteoporosis-perturb-gan/blob/ad77d31/research/treatment/genistein/README.md) describe different interventions and outcomes. The [cognitive trial](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc9433df8a85ea6e8b7974575b8bdeda0f6/research/treatment/genistein/README.md) and [tau predictor](https://github.com/difflabai/osteoporosis-perturb-gan/blob/b76fb13f5ce39894201adf384e2b3c4355b745e0/research/treatment/genistein/model/README.md) cannot turn these into three replications.

[Review COPD](https://github.com/difflabai/copd-perturb-gan/pull/120) · [Review osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) · [Review Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/pull/166)
