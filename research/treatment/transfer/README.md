# Bronchodilator mechanisms beat the linked networks

**Use mechanism and chemistry first in this panel.** We used formoterol and ipratropium as references for two ways of reducing airway tone. The linked score chose glycopyrronium, indacaterol, AZD1981 and ensifentrine, in that order. Three met their [fixed patient endpoint](../trial_effects/TRIALS.md). AZD1981 missed. A fingerprint and a simple action match each found four in four.

Seven of 14 compounds lacked a known reference target. Only ensifentrine of those seven had a verified favorable result. The model kept it among four after removing known matches. There were too few independent positive examples to test transfer to new mechanisms. Two candidates, glycopyrronium and budesonide, were present in the previous neuronal assay training set. Excluding both and known targets left only six candidates and one positive. Replacing the separate ParticleGAN profile with the measured profile retained all four original picks.

## Same patient outcomes, same budget

[Lists committed before results download](https://github.com/difflabai/copd-perturb-gan/blob/873ef6f/research/rounds/2026-12-12-pretrained/picks.json) · [Protocol](PROTOCOL.md) · [Pairwise scores](pair_scores.csv) · [Drug ranks](ranks.csv)

| Method | Verified hits | Unknown | Hits averaging ties | Average precision |
|---|---:|---:|---:|---:|
| Linked networks | 3 | 0 | 3.00 | 0.770 |
| Use the measured disease profile instead | 3 | 0 | 3.00 | 0.781 |
| ChemBERTa and the tau networks | 3 | 0 | 3.00 | 0.782 |
| CellGemma with separate ParticleGAN | 2 | 1 | 2.00 | 0.733 |
| CellGemma with reference cells | 2 | 1 | 2.00 | 0.729 |
| CellGemma before cell input | 2 | 0 | 2.00 | 0.571 |
| Morgan fingerprint | 4 | 0 | 4.00 | 0.958 |
| Shared target and action | 4 | 0 | 4.00 | 0.952 |
| Generated RNA reversal with separate ParticleGAN | 3 | 1 | 3.00 | 0.739 |

Hit counts use four choices and a fixed order for ties. The fourth column instead divides credit equally at a tie. Average precision uses only resolved outcomes. [The full comparison](comparison.csv) includes the other baselines and the range of paired hit differences under all assignments of unresolved outcomes. The same unknown always receives the same value for both methods. Rows labeled strict sensitivity apply the initial cognitive direction or omit the Bayesian verdict from known results, where relevant. [The linked ranking did not qualify for expansion](decision.csv). This assessment reuses the trial outcomes. It cannot be counted as a new clinical sample.

## What is being transferred?

The [forward pass](forward.py) reads the last CellGemma prompt state, before any output sampling, given the molecular structure, name, constant model concentration and gene ranks. It also captures a control before the cell input. Each vector is compared with its no-compound counterpart. [The chemistry code](chemical.py) adds a pretrained ChemBERTa representation and hidden layers of three neuronal tau and viability networks. We combine ranks within each reference and take the better of the two reference scores. The weights were fixed. No model was updated using clinical outcomes. Similarity to a treatment cannot establish direction, tolerable exposure or net benefit.

The released tokenizer for ChemBERTa failed to preserve the complete molecular notation for 11 of 16 molecules including references. Across all projects this affected 22 of 37 inputs. The [explicit parser](chemical.py) kept whole atom symbols and stereochemical annotations, with zero unknown tokens here. We checked that the original tau predictions are reproduced by the reused network layers.

[Inputs](trial_inputs.csv) · [Chemical checks](chemistry.csv) · [Target and action controls](mechanisms.csv) · [Token hashes](contexts.csv) · [Model details](environment.json) · [Reproduce](../trial_effects/REPLAY.md)
