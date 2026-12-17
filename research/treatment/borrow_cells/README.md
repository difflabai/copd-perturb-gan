# Could data from another lab save us a lung cell test?

**No. We picked the same ten drugs.** The only hit was crizotinib, which also cleared the repeat check. Cell growth was low there. All four of the study’s repeat signals came with growth warnings.

![Matches in ten picks without and with extra data. Original test 1 and 1. Repeat check 1 and 1. Other families 3 and 3.](../../../docs/borrow-cells.svg)

[See the drug results](outcomes.csv) · [Compare the methods](MODELS.md) · [What we fixed in advance](PLAN.md) · [Reproduce](REPLAY.md)

## How did we check?

We hid results we already knew. We asked a model to choose ten drugs expected to shift gene activity in the intended direction in lung cancer cells. We then gave it extra data from [another lab](https://perturbseqr.maayanlab.cloud/download) and asked again. The extra lab used leukemia cells, a different kind of cell. We could use its measurements for 290 of 440 drugs.

| Test | Drugs checked | Matched in the full group | Without extra data | With extra data |
| --- | ---: | ---: | ---: | ---: |
| [Original gene test](../repurpose/PROTOCOL.md) | 440 | 30 | 1 of 10 | 1 of 10 |
| [Repeat check](../shared_tests/PLAN.md) | 428 | 4 | 1 of 10 | 1 of 10 |
| [Other drug families](HISTORY.md) | 231 | 16 | 3 of 10 | 3 of 10 |

Each row gives every method the same drugs and ten choices. The repeat check goes back to the original samples. It requires a match on the first plate and again across the remaining plates. The last row uses different drugs with a record of prior approval. Their current availability is uncertain.

## Did this change what to test?

Choosing by chemical similarity found four initial matches. Selumetinib, trametinib, binimetinib and mirdametinib all missed the stricter repeat check at the high level.

In 231 additional drugs we got the same three hits with and without the extra data. Cerivastatin and perhexiline needed concentrations above the existing blood estimates. Entinostat led us to check the lower readings separately. [Why we set entinostat aside](ENTINOSTAT.md)

**Riluzole still needs two lung cell tests. This lab used 4,096 times as much drug as the higher of the two planned levels. It cannot tell us whether either will work.** The lung study used cancer cells. For COPD we need evidence that airways work better after smoking damage, followed by better breathing and everyday activity in people.

[What still needs measuring](plans.csv) · [Read the COPD report](https://difflabai.github.io/copd-perturb-gan/#borrow-cells)
