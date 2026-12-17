# How many more drug comparisons can we make?

**Five more comparisons kept at least three other cell lines. Fourteen more had fewer. None of the 19 passed the repeated gene test.** We would keep the three-line minimum for the main comparison. With only one other cell line, both ParticleGAN runs lost the sole repeat signal in 81 of 200 replays in the bone study.

[Read the comparison](https://difflabai.github.io/copd-perturb-gan/comparisons/#added) · [See all 255 drug results](../../../docs/comparisons/expanded-results.csv) · [See the 24 additional gaps](../../../docs/comparisons/additional-gaps.csv) · [Reproduce the analysis](REPLAY.md)

## What we gained

We compared methods for finding a repeatable change in gene activity. First we looked for lab tests **inside each medicine’s estimated blood range** before choosing the two amounts to compare. We also stopped requiring a prediction from an earlier model. That brought the number of drug and disease comparisons from 85 to 236. The [earlier comparison](RESPONSES.md) used at least three other cell lines for each drug to predict the result in the target cells.

Two extra checks helped explain where we run out of data. First we allowed measurements above the original ceiling of 1.25 µM, up to 10 µM in the target archive, still below the earlier blood estimate for each drug. Then we asked what would happen if we only had measurements from one or two other cell lines. We kept all 236 existing pairs and their predictions unchanged.

| Study | Starting point | Earlier check | Added with 3+ lines | Added with 2 lines | Added with 1 line | Wider total |
|---|---:|---:|---:|---:|---:|---:|
| COPD | 45 | 108 | 4 | 6 | 5 | 123 |
| Osteoporosis | 36 | 121 | 1 | 0 | 0 | 122 |
| Alzheimer’s | 4 | 7 | 0 | 3 | 0 | 10 |
| **Total** | **85** | **236** | **5** | **9** | **5** | **255** |

The 241 with at least three reference lines include the five additions above the old ceiling. All 19 additions have target measurements and all 19 were already shortfalls in the original drug screen. We gained comparisons of model predictions against those measurements. The original 710 incomplete tests are still incomplete.

## What we learned about ParticleGAN

We reused both [frozen response models](RESPONSES.md) in each disease with their original training transforms. We gave all six methods the same compounds and ten places. Their inputs came from measurements in other cells and the earlier disease patterns. The table shows agreement with the measured order from the weakest target response. Higher is better. Positive values indicate that the methods tended to order drugs in the same direction as the measurements.

| Study | Drugs (families) | ParticleGAN runs | Direct regression | Full regression | Median | Repeated signals per ten for every method |
|---|---:|---:|---:|---:|---:|---:|
| COPD | 123 (109) | .131 / .076 | .129 | .132 | .090 | 0 |
| Osteoporosis | 122 (113) | .327 / .424 | .363 | .350 | .218 | 1 |
| Alzheimer’s | 10 (9) | −.297 / −.091 | −.115 | .406 | −.285 | 0 |

All ParticleGAN differences from direct regression have 95% intervals spanning zero. Against direct regression in the bone study they were −.036 (−.237 to +.157) and +.061 (−.105 to +.222). Neither run found an extra repeat signal. Pralatrexate remained the only repeat on the gene test, with a nearby growth warning. None cleared both the gene and growth checks. The three additional medicines in the Alzheimer’s study took the top three places in both ParticleGAN runs. All three missed on the measured result. Ten items in a ten-place list give no choice at all. [Results, warnings, uncertainty](../../../docs/comparisons/expanded-models.csv)

All 19 additions share at least one project and one matching plate position with their references, although the actual plates are distinct. Results might reflect shared lab conditions. Removing data from the same project where possible in the earlier 236 left just 11 lung, nine bone and one neural comparison with repeated responses in at least one other line at both levels. None had the repeated signal. [Measurements across projects](../../../docs/comparisons/separate-projects.csv)

## How much do we lose with a single reference?

We hid data from the original comparison 200 times. On each draw we chose one or two reference cell lines per medicine without replacement. Both levels and all readings from the chosen lines stayed together. Every method received the same draw. We never used the target to select lines. The result below shows how many times the only repeated gene signal in the bone study stayed among the first ten predictions.

| Available lines | ParticleGAN 22 | ParticleGAN 251 | Direct regression | Full regression | Median |
|---|---:|---:|---:|---:|---:|
| All available | 200 | 200 | 200 | 200 | 200 |
| Two | 144 | 176 | 176 | 176 | 142 |
| One | 119 | 119 | 136 | 140 | 119 |

The first row repeats the same complete-data result. None of the 200 draws adds a new drug or donor. In bone, run 251 fell from .421 rank correlation to an average .189 with two other lines and .116 with one. The corresponding differences had 95% ranges of −.454 to −.008 and −.548 to −.054. In lung, even when average rank correlations moved less, the same run retained only 2.8 of its earlier ten picks on average with two lines and 2.2 with one. There was no lung or Alzheimer’s hit to retain.

For a shortcut to replace the original method we required a lower 95% limit above −.05 for each main method, with at least 30 families. Neither shortcut met that rule in any disease. We used 2,000 draws of whole drug families, pairing the comparison within each draw. For this test each family draw also used one of the 200 matched reference selections. The ranges describe variation in drugs and available lines, conditional on the fitted models. [All reduced comparisons](../../../docs/comparisons/hidden-lines.csv)

## How reproducible is the Alzheimer’s ordering?

We checked a separate group of 19 drugs at exactly 3.1 and 6.3 µM in CEGS. HIMG001 and HIMG002 both had repeat measurements at both levels. The archive does not support treating those labels as independent donors. For lamotrigine, modafinil and topiramate the levels fit the earlier blood estimates. For 14 others the high amount exceeded the estimate and two lacked a usable estimate. These 19 overlap the other checks. We do not add them to 255.

For each of five NPC labels, we required at least two plates at each level. We took the weakest individual plate across both amounts and compared the resulting order across available labels. This deliberately examines individual plates separately from the primary first-plate and later-plates comparison. There were 170 pairs from different families with three to five labels. Only 39 retained the same order in every label. Adjusting each plate’s gene profile for the solvent controls before scoring gave 45. Across all pairs of labels the orders agreed 646 times out of 1,133 before adjustment and 662 afterward. These comparisons share drugs and plates.

Of the three drugs within range, lamotrigine ranked ahead of modafinil in all four groups where they could be compared. The other two pairs split three to one. None met the two-level gene criterion. A difference in order is insufficient to establish a useful change in neural function. [Order across cell groups](coverage/alz/cegs_order.csv) · [Measured scores](coverage/alz/cegs_labels.csv) · [Individual model comparisons](coverage/alz/cegs_agreements.csv)

## Can this help with missing tests?

The wider rules let us rank 24 more gaps covering 13 medicines, for 162 in total. Only one additional pair has three other cell lines. We leave the earlier lists, their 19 shared unanswered tests and the 50-test combined plan in place. These are separate from the 19 newly scored **completed** comparisons.

* [13 of the 24](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=excluded) already miss at one or both levels, including all eight new bone comparisons. Nine have a repeated miss on both gene patterns. All 13 overlap the [136 earlier decisions](REUSE.md), so they cannot be counted twice.
* [11 of the 24](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=untested) have no target readings at the chosen amounts. Four are lung and seven neural. Modafinil, cycloserine and vandetanib already missed at different levels. A change of amounts cannot erase the earlier result. Six of the 11 have two nearby growth measurements within the earlier blood estimate without a warning. That does not show safety or adequate tissue exposure. Midodrine and tretinoin exceed a later blood estimate at the proposed higher amount.
* [Bortezomib](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=extension&q=bortezomib) ranked first in all six lists for 26 unresolved bone comparisons. In THP1 cells, all three individual readings at the lower amount were below .072 against a .124 cutoff. The first reading was .0585 and the later plates combined gave .0752. Growth measurements also raised warnings. The higher amount alone cannot change the decision for these levels.

## Limits and verification

The [design](https://github.com/difflabai/copd-perturb-gan/commit/8df347e8095f4ef4cb1cd04285926722ed7b347f) followed inspection of feasibility and earlier decisions. We locked the [inputs, predictions and lung list](https://github.com/difflabai/copd-perturb-gan/commit/8446b8583c081484f158c0edfd4020fc76af1d7b), [bone list](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9677c9ab9555c21c5e1bef92d58c0819bf59fe49) and [neural list](https://github.com/difflabai/alz-perturb-gan/commit/3599d7ecd11cd78c42a1e8e84c5261f7537a2db1) before joining outcomes in this replay. We checked 604 distinct source profiles at 978 landmark genes. The same profile can contribute to more than one comparison. No additional target measurements, donors or patient data were collected. The disease-specific results come from different cell models. Never pool them as evidence of patient benefit.
