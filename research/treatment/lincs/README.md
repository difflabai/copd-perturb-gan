# Can drug RNA improve five airway choices?

[Decision rule](PROTOCOL.md) · [Directly measured versus estimated genes](DEPTH.md) · [How we checked CellGemma](CELLGEMMA.md) · [Reproduction](REPLAY.md)

The [archive](generated_qc.csv) contains 2,070 drug predictions and 270 blank controls. Of the drug predictions, 2,068 reached the 320-token limit. Each emphysema input had a median of 12 nonzero responses on the 962 available landmark genes per drug draw. We replayed the 2,340 original draws and verified their projections. A zero in a short output cannot distinguish an unchanged gene from a gene the model never listed.

The [mapping](links.csv) covers 87 of 115 parents with an exact structural match and qualifying 24-hour data. The [signature index](signatures.csv) records every matched condition. In this screen the selected concentration matters. Count a slot only when the drug clears the threshold at the chosen level.
