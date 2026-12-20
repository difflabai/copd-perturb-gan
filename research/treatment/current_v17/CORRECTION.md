# Correction to airway transfer

20 December 2026. In the [first attempt](https://github.com/difflabai/copd-perturb-gan/commit/c35fc822f85e9bf42ed418f1fe28a3e964b7afac), the six-axis comparisons used two different orders. This renamed three scores, moved them into the wrong slots of each controller and removed the wrong one when dropping generator inputs.

| Slot on the first attempt | Data actually used | Corrected source |
|---|---|---|
| Six direct | ParticleGAN | Direct |
| Six compressed | Direct | Compressed |
| Six ParticleGAN | Compressed | ParticleGAN |

That run gave the main search 4 hits in 10 choices. Exclude its controller results from the comparison. Single RNA directions and the earlier cross-cell recognition test used named keys. Their labels were correct.

Use the names of the fitted directions, RNA sources and CellGemma inputs to construct the keys. Select exclusions by key. Test with three deliberately different matrices, and check the four contexts independently. Repeat all 72 ParticleGAN fits without reusing old proposals. Preserve the [plan](BRONCHIAL_LEARNING.md), all conditions, families, seeds, thresholds, scoring program and decision rule. Retain the original measurements and forward passes. Lock the replacement lists before rescoring. We know the outcomes. The repeat diagnoses the code and cannot supply a new independent test.
