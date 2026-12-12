# Did the separate models learn a portable COPD contrast?

**Keep both outputs as diagnostics.** We recovered the difference in the training cells, but neither tissue met the [joint criteria for new donors](INDEPENDENT.md). In particular, the direction from the alveolar type 2 (AT2) models disagreed with the independent lung cohort. That makes their choice fragile even for ranking RNA changes in the same tissue.

## AT2

At the end of training the separate networks reproduced 96–101% of the training gap with [seed agreement](independent_agreement.csv) above 0.95. Each set of networks used the same 3,000 total updates as the alternating model. Learnable capacity doubled. Smaller scores and errors are better.

| Evaluation | Method | Energy | Group contrast error |
| --- | --- | ---: | ---: |
| Held out | Pooled | 1.616 | 1.334 |
| Held out | Empirical | 1.627 | 1.431 |
| Held out | Alternating | 1.682 | 1.333 |
| Held out | Separate | 1.751 | 1.432 |
| GSE171541 | Pooled | 2.406 | 1.893 |
| GSE171541 | Empirical | 2.536 | 2.663 |
| GSE171541 | Alternating | 2.606 | 1.899 |
| GSE171541 | Separate | 2.767 | 2.616 |

The mean cosine with the held-out contrast was +0.460. Against GSE171541 it was −0.223, with a negative average at all three checkpoints. We evaluated the same external donors in each split. [Learning curves](independent_learning.csv) · [Fold checks](independent_tests.csv)

## Basal cells

On the [eight COPD and eight healthy donors](../basal/PROTOCOL.md) we held out two of each group at a time. The mean energy score improved from 1.502 for the observed training distribution to 1.454 for separate fits. This held in four of four splits. Error in the group contrast worsened from 2.376 to 2.411. Only one split improved. An accurate distribution of cells alone cannot establish the drug direction. [Diagnostics](../basal/independent_tests.csv) · [Learning curves](../basal/independent_learning.csv)

We [locked the secondary rankings](../basal/independent_priorities.csv) before viewing the treated arrays. At 320 tokens, the separate AT2 models put budesonide first and the basal models put luteolin first. Both put quercetin fifth out of eight. Even the leaders' mean scores were slightly negative. No single one of these ranks warrants a treatment claim.

## Replay

Use the [original frozen inputs](README.md#replay) and the [basal data](../basal/PROTOCOL.md). The commands regenerate the projections from stored weights. To train from scratch, use fresh copies without the corresponding independent directories and add `--train` to the two fit commands.

```sh
python -B -m unittest test_independent test_contrast
python -B independent.py /path/to/data/processed
python -B independent.py /path/to/basal/downloads --basal
cd ../basal
python -B benchmark.py /path/to/data/raw --separate
```
