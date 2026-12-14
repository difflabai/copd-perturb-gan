# How well did training profiles recover changes in airway basal cells?

**Use the measured group difference as a reference.** Separate ParticleGAN fits recovered 183 of 375 additions to CellGemma’s top 1,000 source genes across held folds. The direct training difference recovered 184. The joint model recovered 1 and reproduced only 0.6% of the length of the measured rank change. Shrinking the direct difference toward zero gave the smallest rank error. None of these measures tests a treatment effect.

Severe COPD and smoking history are confounded here. The comparison uses eight donors per group and a fixed lung expression template. See the [donor split and full RNA results](../current_v17/FULL_RNA.md), the [diagnostic plan](RANKS.md) and the [intervention comparison](PROTOCOL.md).

| Estimate | Additions predicted | Also observed | Relative length | Cosine | Rank error | Error after mean shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No change | 0 | 0 | 0.000 | – | 1.0000 | 1.0000 |
| Training mean difference | 349 | 184 | 0.865 | 0.584 | 0.8108 | 0.8072 |
| Training difference with shrinkage | 257 | 134 | 0.684 | 0.574 | 0.7773 | 0.7748 |
| Mean in eight components | 348 | 184 | 0.864 | 0.584 | 0.8097 | 0.8058 |
| Components with shrinkage | 269 | 137 | 0.701 | 0.576 | 0.7788 | 0.7764 |
| Joint ParticleGAN | 2 | 1 | 0.006 | 0.001 | 1.0001 | 1.0003 |
| Separate ParticleGAN fits | 348 | 183 | 0.880 | 0.581 | 0.8228 | 0.8190 |

An addition is a gene that enters a top-1,000 list in the second group relative to the first in the **same fold**. Counts sum across folds and can repeat a gene. Volunteers enter only one held fold. The other quantities are averages across folds with equal weights. Length compares the norms of predicted and measured changes. Rank error is mean squared error divided by the error from predicting no change. A value below one means better prediction. The last column uses the second gene list in the prompt after adding the fixed Tahoe average change.

[Fold data](ranks.csv) · [Pooled prompt differences](states.csv) · [Code](ranks.py) · [Tests](test_ranks.py)

To reproduce, run from the COPD treatment branch’s `research/treatment/cell_state` directory using the same model revision as [the prompt comparison](PROTOCOL.md), the current project's repository root and its [reconstruction data](../current_v17/README.md).

```sh
python -B -m unittest test_ranks
python -B ranks.py "$PROJECT_ROOT" "$DATA_ROOT"
```
