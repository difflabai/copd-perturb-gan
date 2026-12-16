# Did going beyond the product lists help with COPD?

**We’d set BIIB021 aside.** At the two levels that first looked promising, only one of six plates met the gene target. At higher levels the gene change repeated, but cell growth fell and the smoking comparison disagreed. [Check the separate plates](../wider_plates/README.md)

## What the original combined readings showed

The earlier analysis had one combined result at each level. We found the separate plates behind those results.

We screened 4,034 additional compounds outside the two product lists. **4** could pass both checks at some assumed blood level. None had consistent repeats at both levels. Some may be sold elsewhere or under another name. Our screen cannot establish availability.

| Compound | What limits the result? |
|---|---|
| BIIB021 | The lab levels were 0.0412 and 0.1235 µM. They fit the rule only if the peak of free drug was at least 0.123457 and below 0.37037 µM. [The cancer study](https://www.annalsofoncology.org/article/S0923-7534%2819%2937047-4/fulltext) reports total drug. |
| Abexinostat | [Human data](https://pmc.ncbi.nlm.nih.gov/articles/PMC12123727/) give a total peak. Neither possible pair held up when we accounted for smoking. One pair reused a single growth test. |
| Dapivirine | Even the [average total peak in plasma](https://www.ema.europa.eu/en/documents/outside-eu-product-information/dapivirine-vaginal-ring-25-mg-product-information_en.pdf#page=15) with the vaginal ring was more than 500 times below the level needed. |
| Carbachol | The [eye product](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f28d7a56-e079-4a8b-ad81-9a97c780de67) does not establish exposure in the lungs. The smoking comparisons disagreed with the initial result. |

For BIIB021, the mean in Table 4 was 1,482 ng/mL. Using parent mass gives 4.65 µM total. About 2.66% to just under 7.97% would need to be free for this pair to be selected. Using the authors’ rounded 3.6 µM instead gives 3.43% to under 10.29%. These are requirements under two assumptions, not measured fractions. Neither gives the concentration in lung cells. A [separate airway study at higher levels](../hsp90/README.md) raises a concern about the tiny hairs that move mucus. Keep this compound as a lab comparison only.

[All 5 possible ranges](review.csv) · [Human studies and chemical identity](sources.csv) · [Main report](../../../README.md)

## How we checked

We revisited all structures marked `other` or `history` in the [expanded search](../extended/REPLAY.md). We knew the measured results before this review. At every possible free blood peak, select the highest measured concentration at or below it and the next highest at most half as large. The next measured concentration ends the range. A higher peak can change the selected pair. We retained every range in which both gene averages exceeded the original cutoff and both growth checks cleared 80% of untreated growth. No drugs were added to the main list.

We replayed the [earlier checks](../extended/FOLLOWUP.md) on each selected pair. We counted individual profiles above the cutoff, distinct growth measurements and agreement with the ParticleGAN 0.18.1 pattern. The smoking check needs five of six positive comparisons and a median above 0.05 at both levels. Repeats are separate archived profiles, not additional people.

The exposure calculation is illustrative. We divided each necessary level by the study’s total peak to find the fraction that would have to be free. We converted ng/mL to µM using parent masses calculated from the matching [Open Targets](https://platform.opentargets.org/) structures with RDKit 2025.09.6. Values above 1 are impossible fractions. An upper bound on a fraction can rule out a pair in that scenario but cannot establish it. A group summary cannot rule out other exposures or show a concentration in tissue. We did not equate peaks in blood with 24 hours in cells. Blank entries are unknown or inapplicable.

Run in this directory with Python 3.11 or newer. The source rows are transcribed from the linked reports. The program verifies the inputs, matches complete chemical identifiers, rebuilds all qualifying ranges and compares them to the [saved ranges](../extended/windows.csv).

```sh
python3 -B windows.py --check
python3 -B -m unittest test_windows
```
