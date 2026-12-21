# Did a wider search find a COPD candidate?

**Thirteen of 20 still passed both airway tests.** ParticleGAN proposed 17 extra compounds. Five passed. None survived selection. Letting the proposals vote on one pick per group kept one of those five and cost another pass. A random forest found 16.

![The earlier rule, the wider search and a vote all found 13 airway passes in 20. The random forest got 16.](../../../docs/signed.svg)

## Which medicines came up?

**Vorinostat** appeared in two of 192 lists for its group, once with each training seed. That put it seventh among the extra choices. Both later tests passed, but a required earlier reading was missing. It placed 50th in that group under the learned rule. It was the only one of our 17 additional compounds on the medicine lists.

In [the two lab tests](RECHECK.md), the human bronchial cell half-response came at 0.933 µM. A 35% response in rat thyroid cells took 14.17 µM. The [prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cd86ee78-2781-468b-930c-3c4677bcc092) reports a mean peak total blood level of 1.2 µM in a cancer setting and warns about blood clots. Neither culture concentration tells us the free exposure in a damaged human airway. [Other cells showed warning signs](THREE.md). The assays use an inherited CFTR defect. We lack evidence of improved mucus clearance after smoke damage at tolerable exposure.

Of our 20 picks, 16 changed the [bronchial signal](https://pubchem.ncbi.nlm.nih.gov/bioassay/743267). Thirteen of these also passed the [second test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743402). Twelve passed the original early screen as well.

We would check whether a compound changes airway function and preserves cell health. An extra pass on a channel variant cannot answer either question for smoking-related COPD. [Our comparison in people](SECOND_GENE.md)

## How the model chose

We gave [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) **16 predictions per compound**. In [the first version](ITERATION.md), every prediction could only add to the score. A misleading signal could only be ignored. This time the model could also count it against a compound. We kept the same chemical families together and set aside one group of families at a time. Each method got five choices in each of the four groups.

**1,099 compounds in 737 families. There were 96 passes and one unclear outcome.** An inconclusive control uses up a slot. We gave no credit for missing tests. Success requires all later checks for a compound. Previously catalogued means a prior list or a link to a phase 4 record. It does not prove availability, suitability or safety. [All catalogued matches](signed/registered.csv)

| How we picked 20 | Passed | Unclear | Passing families |
| --- | ---: | ---: | ---: |
| Nonnegative weights | 13 | 0 | 12 |
| Allow negative weights | 13 | 0 | 12 |
| Fixed examples | 13 | 0 | 12 |
| Random weights | 12 | 0 | 11 |
| Small changes | 15 | 0 | 13 |
| Match training spread | 14 | 0 | 12 |
| Random forest | 16 | 0 | 15 |
| Shuffled training | 5 | 0 | 5 |

The forest here is the original random forest. We used the same budget for every comparison. The difference between the new ParticleGAN rule and that forest ranged from **−5 to 2** passes in 10,000 paired resamples of chemical families (central 95%). Compared with the earlier rule, it ranged from **−2 to 2**. Only the two comparisons with shuffled data cleared the rule. We needed a clear advantage over all [22 comparisons](signed/tests.csv). We did not promote this rule.

## Where did the extra proposals go?

We scored 64 starting sets of weights on the training groups. We used the best 24 as examples. Each round, two independently seeded fits each proposed 24 new sets of weights per held group after 1,200 training steps. We kept the best training choices for the next round, then averaged the two winning sets of weights. The table counts a compound once if any proposal up to that round placed it among its group’s first five and no starting list did. We never credit the entire pool as a shortlist.

| Round | Extra compounds so far | Passed | Unclear | Extras kept | Passes in final 20 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 1 | 0 | 0 | 13 |
| 2 | 12 | 4 | 0 | 0 | 12 |
| 3 | 13 | 4 | 0 | 0 | 13 |
| 4 | 17 | 5 | 0 | 0 | 13 |

Over four rounds the model reached **17 extra compounds** in 768 proposals, including 8 that [positive weights could not reach](CHOICE.md). One of the previously unreachable compounds passed. The final lists took all 20 choices from the original pool of 76 compounds. The final sets of weights put an average of 1.2% of their total absolute weight on negative terms. A negative weight discounts a prediction. It cannot tell us whether a drug is harmful.

With a quarter, half and all the training families, the numbers of passes were **10, 14, 13** respectively. At full size the two individual seeds found 12 and 13 passes. We completed 96 new ParticleGAN fits and reused the first rounds and fixed examples from the previous comparison. All 224 fit records here had proposals. [Training histories](signed/progress.csv) · [Choices in each group](signed/diversity.csv) · [All comparisons](signed/orders.csv.gz)

## What if we reserve one slot?

After seeing the results above, we [fixed a second rule](AGREEMENT_PLAN.md). We kept the first four in each group. We then took an extra compound if we had one, choosing the one that appeared most often. Our [choices](https://github.com/difflabai/copd-perturb-gan/commit/a66d3616c2fee5edd1d77549692c36d2c4fde23b) preceded the new grade. We already knew the assay results. These votes reuse predictions and do not count as independent measurements.

The vote changed three choices. One new pass replaced another and two failures replaced failures. It found no alternative for one group. In a separate budget for extra tests, this would have spent three slots for one pass.

| Group | Extras | Votes out of 192 | Extra substance | Its test | Previous fifth |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 0 | — | Kept fifth | — | fail |
| 2 | 1 | 1 | [57260186](https://pubchem.ncbi.nlm.nih.gov/substance/57260186) | fail | fail |
| 3 | 2 | 2 | [131438621](https://pubchem.ncbi.nlm.nih.gov/substance/131438621) | fail | fail |
| 4 | 14 | 16 | [26662443](https://pubchem.ncbi.nlm.nih.gov/substance/26662443) | pass | pass |

Groups 1–4 correspond to folds 0–3 in the data. Voting on the entire list found 13 passes. Giving more points to earlier positions found 14. For the one-slot rule the paired 95% range versus the learned rule was −2 to 1 passes. The rule cleared 5 of 39 comparisons. We will not use it to advance a medicine.

[Extra tests](agreement/spending.csv) · [Every substitution](agreement/slots.csv) · [All proposal votes and outcomes](agreement/evidence.csv.gz) · [Paired checks](agreement/tests.csv)

## How to check

Both comparisons use the same previously studied compounds. The [search plan](https://github.com/difflabai/copd-perturb-gan/commit/397079577c96c9bbae36bdb89545b7dff94b9aab) came before training and the [ordered lists](https://github.com/difflabai/copd-perturb-gan/commit/15b1fa7ca656d53499f934c3be32a6e0d34697b4) before grading. We [registered the voting idea](https://github.com/difflabai/copd-perturb-gan/commit/e65181dde99d4c7b88a73f5f16adb9fb0939278e) separately. This is retrospective development. The [original assays and limitations](RECHECK.md) still apply.

From this directory with the [project environment](README.md), replay the stored proposals, selections, paired comparisons and chart.

```sh
python signed_fit.py --check
python signed_eval.py --check
python agreement_fit.py --check
python agreement_eval.py --check
python signed_chart.py --check
python -m unittest test_signed test_agreement test_signed_grades
```

Add `--refit` to the first check to repeat the new training with the released package. See the [original training settings](ITERATION_PLAN.md). No fit in this comparison used a private patch.
