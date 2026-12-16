# Could blood studies close the gaps in our COPD search?

**We could check three more medicines. All three fell short.** Of 529 medicines we’ve now checked 169. We still need data for 360.

**Avanafil gives us a way to compare the models.** Chemical similarity put it in the first ten. Neither main ParticleGAN list did. The original lung gene readings used too much drug for the [blood measurements](https://pmc.ncbi.nlm.nih.gov/articles/PMC9291160/) and [binding estimate](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1d04e17d-7399-430a-a8bb-fa1912b155e9). Cell growth already cleared our minimum at two lower levels. We need the gene readings there. This would test the predictions. We have no evidence here that avanafil helps breathing.

| What we could now check | Gene result | Usable plates at each level |
|---|---|---|
| [Clofarabine](https://pubmed.ncbi.nlm.nih.gov/14695132/) | Fell short | 2 and 2 |
| [L-tryptophan](https://pmc.ncbi.nlm.nih.gov/articles/PMC2818099/) | Fell short | 3 and 2 |
| [Azelaic acid](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2015/207071Orig1s000ClinPharmR.pdf#page=9) | Fell short | 1 and 1 |

We used a separate adult leukemia study for clofarabine. The result held across the range reported for seven adults. The tryptophan data came from mixed amino acid drinks. The azelaic acid study measured blood levels above background after skin treatment. None tested COPD. A useful next step for any promising result would be to check whether airway cells from people with similar smoking histories can clear mucus more effectively without losing function.

The repeat ParticleGAN list included **ciclopirox**. A [small skin study](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3c22416e-4293-4ba5-a983-137cbc6022db) reported a total peak of 0.121 µM, just below 0.123 µM for the first pair. That close call stays open. In other formulations or studies, levels may differ.

[Look up all 529 medicines](https://difflabai.github.io/copd-perturb-gan/#blood-data) · [What changed for each medicine](updates.csv) · [Blood measurements and sources](thresholds.csv) · [Patient studies](../direct_trials/README.md)

## What did we learn?

We applied human measurements to **23** previously open comparisons. Three could be assessed, 13 had every lab reading above the blood estimates, and 7 still lacked a clear pair. A lab test above the blood estimate stays open. We still have no usable estimate or upper limit for **71** medicines. [All earlier blood gaps](inventory.csv) · [All current results](current.csv)

None of the six new comparisons across the three projects came from the original top tens. The frozen ParticleGAN 0.18.1 scores agreed with all six gene shortfalls. Both methods used the same drug measurements. We learned which tests can be compared. The results do not tell us which method is better.

## Repeat measurements

**124 of the 169 shortfalls held up** when we required usable samples from at least two plates at each level. We could check 117 at the original levels and 7 at other levels. 45 still need repeats. Repeated plates cannot tell us how many people would benefit. [Repeat counts](quality.csv) · [How we checked](../quality/REPLAY.md)

## Which level first?

Checking the lower level first would have saved **159 second measurements in 169 comparisons**. All of these fell short, so that saving may overstate what to expect in a new search. For **52** open comparisons the higher reading already missed the gene target. Testing just its lower partner cannot change that pair. [Individual pairs](pairs.csv) · [Missing partners](partial.csv) · [Original model comparisons](../first_result/README.md)

## Shared measurements

For **42 medicines** in this project, we already have growth data at levels where new gene readings could settle a comparison. 12 were in the top ten for at least one ranking. [See the tests in order](stages.csv) · [All levels and growth results](measurements.csv) · [How much uncertainty is left between methods](bounds.csv)

Across all three projects, **65 medicines** give us **99** possible comparisons. Two need one gene reading each. The other 97 need two. A choice of five levels covers all 97, using two per comparison. Choosing from two levels alone covers 93. We still need 196 cell-specific readings before repeats. Only 19 of the 97 had a second original blood reference. Using all the recorded estimates together leaves 96 of 97 with a plan. [Every combination](grid.csv)

![Two levels cover 93 of 97 comparisons. Five cover 97, with 82 reaching at least a quarter of the estimated peak.](coverage.svg)

[What we counted](PLAN.md) · [Sources, exclusions and reproduction](REPLAY.md) · [Earlier comparison](../common_levels/README.md)

These are research questions. Blood measurements in different populations and formulations cannot establish sustained tissue exposure, safety or treatment benefit.
