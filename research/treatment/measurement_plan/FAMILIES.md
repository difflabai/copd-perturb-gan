# Where can we check the models under the same lab conditions?

**Thirteen open COPD comparisons have enough matches, up from seven.** We found studies of other drugs at both exact amounts in the same three cell lines. We can hide their results in the target cells and try to predict them. The thirteen medicines still need their own measurements.

[See the chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#families) · [The 13 comparisons](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=openmatch) · [All 162](../../../docs/comparisons/family-matches.csv) · [Which compounds matched](../../../docs/comparisons/family-members.csv) · [Plan](FAMILY_PLAN.md) · [Reproduce](REPLAY.md#compare-other-families)

## Which tests gained useful comparisons?

The [earlier check](EXTEND.md) counted how many other drug families had a measurement at each amount. Different drugs could supply the two examples. We went back for **all** the eligible amounts, including ones we had only needed for the missing tests. We counted a family here only if **one compound** had both amounts. We required 30 families so a few similar compounds could not decide the result.

| Which tests had at least 30 families? | COPD | Osteoporosis | Alzheimer’s | Total |
|---|---:|---:|---:|---:|
| Tests with two amounts in other cells, before checking families | 68 | 26 | 68 | 162 |
| Both amounts in at least three lines, earlier data | 9 | 9 | 0 | 18 |
| Both amounts in at least three lines, full archive | 65 | 12 | 0 | 77 |
| At least three lines in common with the medicine | 23 | 6 | 0 | 29 |
| The same three lines across every comparison compound | 15 | 6 | 0 | 21 |
| Of those, still open if we keep existing misses | 13 | 0 | 0 | 13 |

**Papaverine in the COPD study** went from two to 98 families at both exact amounts in the same three lines. It is the only one of the 13 with two growth readings under the earlier blood estimate and no nearby warning. Four lung cell readings are still missing. That makes it useful for testing a prediction. We have no evidence here that it improves breathing. These data cannot establish safety.

**Rabeprazole in the osteoporosis study** has 43 families at the lower amount and 86 at the higher amount. Only 35 include a compound measured at both. Requiring three other lines at both amounts leaves 24 families. Requiring three of the six lines used for rabeprazole leaves nine. Fixing the same three lines for everyone leaves six. A new result could still [help compare the shortlists](RESPONSES.md#which-shared-test-has-the-most-supporting-information).

**For Alzheimer’s**, no comparison has more than two families under the strict rule. For [14 tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=nearbycells), other compounds have enough data at 0.37 and 1.11 µM. The tests use 0.37037 and 1.11111 µM. We keep these nearby amounts separate and never pool concentrations. An agreement on nearby amounts would still need checking at the intended ones.

## What counts as a match?

We started with 162 of the original 710 gaps. These have two usable concentrations in other cells. Of the 162, 114 could still pass if we retain the earlier gene readings. The other 48 already include a miss at an amount used for this comparison. A miss at an amount in a cell line cannot rule out a medicine for a person.

We recovered 4,305 qualifying study, compound and concentration combinations across 535 different compound identifiers. This includes 1,509 previously unused combinations. We require verified material, the same 24-hour time, at least two separate plates per amount in the target cell line and in each other line, and the same chemical parent. We exclude the target and its plates from the other lines. For the neural comparison we also exclude NEU. Each member of a family contributes at most one entry per test, with one compound selected per family. Plates and cells are technical measurements. They add no patients or donors.

For each missing comparison we chose the three available lines with the most qualifying families. We broke ties alphabetically and selected the first compound identifier in each family. We used only metadata. A fixed triple can be a subset of the lines originally available for the medicine. Tests sharing the same amount pair and triple share one comparison panel. There are 21 distinct panels for the 35 questions including nearby amounts. We do not have 35 independent studies.

The 30-family threshold, exact rule and limited allowance for nearby amounts were [recorded before fitting](https://github.com/difflabai/copd-perturb-gan/commit/f2f66a8c751d19827e41ee8cd554ce9755a8961c) after we inspected coverage. The nearby allowance permits a ratio of at most 1.002 in either direction at each concentration. Matching measurements from other cells cannot supply a missing result in the target cells. This analysis does not change any of the 710 original decisions.
