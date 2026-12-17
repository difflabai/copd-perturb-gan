# Did counting cells uncover a treatment lead for COPD?

**No.** The images let us check ten more medicines with incomplete results. All 34 first gene readings fell short. We would put these repeats behind more promising experiments.

**Regorafenib.** It passed the earlier growth check at the high level but only 38% as many cells appeared in the images as in the controls. At the next level the count was 79%. Only the higher result held up under stricter checks. Both levels exceeded the blood estimate.

![Regorafenib in lung cancer cells. 38% and 79% of control at 10 and 3.33 µM. Both exceeded the blood estimate.](../../../docs/image-counts.svg)

[Results by medicine](drugs.csv) · [See the model comparison](MODELS.md) · [Back to the drug search](https://difflabai.github.io/copd-perturb-gan/#image-counts)

## What did the images add?

We compared the cell counts reported in [a separate image study](https://github.com/broadinstitute/lincs-cell-painting/tree/061870127481dcd73c29df85ebcfddeac2ed0828/profiles/cell_count) after 48 hours. If there are fewer cells, a change in gene activity could reflect cell loss or slower growth. These are cancer cells. We cannot infer whether an airway damaged by smoking would recover.

| How far we got | Medicines |
| --- | ---: |
| Same drug in both sources | 339 |
| Two image levels within the earlier blood estimate | 144 |
| Also had gene readings near two levels | 93 |
| Also had repeat gene tests at both levels | 72 |
| Passed both repeats at both levels | 0 |

Of the 144 with images at two levels, **92** lacked growth results from our earlier PRISM screen near those levels. Of those 92, **19** were among the medicines with too little data. For 10 we could link the new counts to gene readings at two levels.

Deferiprone, doxapram, esmolol, flavoxate, labetalol, minoxidil, moclobemide, orlistat, penciclovir and voriconazole all had image counts that did not trigger a warning on the matched tests. None of the [34 first readings](new_pairs.csv) reached the gene target. None of the 10 had repeat gene readings at both levels. Their original verdict stays open.

We used concentrations within a factor of 1.25 of each other and required different levels for both tests. Matching reported concentrations gave 88 pairs of levels across drugs, one per medicine. Widening to a factor of two gave 131 medicines. Neither check found a drug with two repeated gene changes.

## What should we set aside?

Bupropion had a single gene signal at 0.041 µM. Five image plates gave a median of 104% of control there. That makes a large drop in cell number less likely in this test. Only one original gene sample passed quality checks, and the comparison accounting for smoking history was weak.

Four of five high-level gene matches were in the image study. All four had low counts at the two highest levels. Only midostaurin and mirdametinib met the stricter rule. Disulfiram was the only incomplete case with strong warnings at two levels under the earlier blood estimate.

Within the [earlier blood estimates](../parent_levels/current.csv), 17 drugs had low counts at two or more levels and 6 did under the stricter rule. The estimate is a screen for plausible exposure. It cannot establish what reached an airway. We found images near one level each for baricitinib and nevirapine. Neither had both planned levels. The low count for nevirapine came from the outer row where control wells also gave false alarms.

**Why the stricter rule matters.** Seven of 112 comparisons with solvent alone raised a warning. All seven came from row A. We checked different batches, plate positions and cutoffs. A stricter warning also had to hold across repeats away from outer rows. None of the seven solvent comparisons passed that check. Counts can also change when the imaging software misses cells. A clear count cannot establish safety.

[Every level](linked_levels.csv) · [RNA links](linked_rna.csv) · [Earlier high-level matches](../specificity/README.md) · [Proposed tests](plans.csv) · [Position effects](POSITIONS.md) · [Reproduce the comparison](REPLAY.md)
